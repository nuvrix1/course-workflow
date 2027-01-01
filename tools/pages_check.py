"""Exercise Pages and compare its courses with isolated local template builds."""

import argparse
import re
from contextlib import ExitStack, contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

import pilot_check
from browser_check import expect, session
from browser_check import serving as serve_template
from courseflow.build import compile_course
from playwright.sync_api import expect as pw
from playwright.sync_api import sync_playwright

PREFIX = "/course-workflow/"
TEMPLATES = {
    "ece210": ("unit-loading", "ECE 210 · Measuring a sensor", pilot_check.circuits),
    "ece313": ("unit-readings", "ECE 313 · Probability at the display", pilot_check.probability),
}
ACTIVITIES = ["Prelecture", "Checkpoint", "Homework"]
CATALOG = {"ece110": "ECE 110", "ece210": "ECE 210", "ece313": "ECE 313", "math416": "MATH 416"}


class ProjectHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_head(self):
        if not self.path.startswith(PREFIX):
            self.send_error(404)
            return None
        self.path = "/" + self.path.removeprefix(PREFIX)
        return super().send_head()

    def list_directory(self, path):
        self.send_error(404)


@contextmanager
def serving(site):
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(ProjectHandler, directory=site)) as http:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}{PREFIX}"
        finally:
            http.shutdown()
            worker.join()


def course_list(page):
    pw(page.locator("thead th")).to_have_text(["Course Name", "Units", "Questions", "Action"])
    pw(page.locator("tbody a")).to_have_text(list(CATALOG.values()))
    pw(page.locator("main nav a")).to_have_text(["Study offline", "Build a course", "GitHub"])
    active = page.get_by_role("tab", name="Active Courses", exact=True)
    inactive = page.get_by_role("tab", name="Inactive Courses", exact=True)
    names = page.locator("tbody tr:visible th a")
    pw(active).to_have_attribute("aria-selected", "true")
    pw(names).to_have_text(list(CATALOG.values()))
    names.first.hover()
    pw(page.locator("tbody tr").first).to_have_css("background-color", "rgb(242, 245, 188)")
    active.press("ArrowRight")
    pw(inactive).to_be_focused()
    pw(page.locator("#empty-inactive")).to_be_visible()
    inactive.press("Home")
    for course in CATALOG.values():
        page.get_by_role("button", name=f"Make inactive · {course}").click()
        pw(active).to_be_focused()
    pw(page.locator("#empty-active")).to_be_visible()
    inactive.click()
    page.reload()
    pw(inactive).to_have_attribute("aria-selected", "true")
    pw(names).to_have_text(list(CATALOG.values()))
    check_width(page)
    for i, course in enumerate(CATALOG.values()):
        page.get_by_role("button", name=f"Make active · {course}").click()
        pw(names).to_have_text(list(CATALOG.values())[i + 1:])
    inactive.press("ArrowLeft")
    pw(names).to_have_text(list(CATALOG.values()))


def blocked_storage(browser, base):
    with session(browser, base) as context:
        page = context.new_page()
        page.add_init_script("Object.defineProperty(window, 'localStorage', {value: null})")
        page.goto(base)
        page.get_by_role("button", name="Make inactive · ECE 313").click()
        pw(page.locator("#storage-error")).to_be_visible()
        page.get_by_role("tab", name="Inactive Courses", exact=True).click()
        page.locator('tbody a[href="ece313/"]').click()
        pw(page.locator("#catalog")).to_be_visible()


def check_width(page):
    page.evaluate("document.fonts.ready")
    expect(
        page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
        f"Horizontal overflow on {page.url}",
    )


def course_links(page, base):
    page.goto(base + "ece210/pages/u03.html#slide-5")
    pw(page.locator("#slide-5 h2")).to_have_text("Op-amp voltage follower")
    pw(page.locator("#slide-5 .film")).to_be_visible()
    for link, topic in (
        ("ece210/pages/u14.html#topic-3", "#topic-3"),
        ("ece313/pages/u06.html#topic-7", "#topic-7"),
    ):
        page.goto(base + link)
        slider = page.locator(topic).get_by_role("slider")
        pw(slider).to_be_visible()
        initial = slider.input_value()
        slider.press("ArrowRight")
        pw(slider).not_to_have_value(initial)
        check_width(page)


def assignment_menu(page, pilot):
    trigger = page.locator("details.switcher > summary" if pilot else ".switch button")
    menu = page.locator("#assignments")
    pw(menu).to_be_hidden()
    trigger.click()
    pw(menu).to_be_visible()
    pw(menu.get_by_role("link", name="Print Assignment View")).to_be_visible()
    for activity in ACTIVITIES:
        pw(menu.locator(f'a[data-to="{activity.lower()}"]:visible').first).to_have_text(activity)
    check_width(page)
    page.keyboard.press("Escape")
    pw(menu).to_be_hidden()
    pw(trigger).to_be_focused()
    trigger.click()
    menu.locator('a[data-to="checkpoint"]').first.click()
    pw(page.locator(".stages [aria-current]")).to_have_text("Checkpoint")
    pw(menu).to_be_hidden()
    check_width(page)


def player_controls(page, pilot):
    slide = page.locator("article:visible")
    player = slide.locator(".film .player")
    rate = "Playback speed" if pilot else "Playback Rate"
    for label in ("Play", rate, "Captions", "Enter fullscreen"):
        button = player.get_by_role("button", name=label, exact=True)
        pw(button).to_be_visible()
        pw(button).to_be_enabled()
    pw(player.get_by_role("slider", name="Seek")).to_be_visible()
    pw(slide.get_by_role("checkbox", name="Pause after each idea")).to_be_visible()
    pw(slide.locator(".transcript summary:visible")).to_have_text("Transcript")
    pw(slide.get_by_role("button", name="Prev", exact=True)).to_be_disabled()
    pw(slide.get_by_role("link", name="Next", exact=True)).to_be_visible()


def pilot_worksheet(page):
    slide = page.locator("article:visible").get_attribute("id")
    page.locator("details.switcher > summary").click()
    page.locator("#assignments .print-link").click()
    answers = page.get_by_role("checkbox", name="Include answers")
    pw(answers).not_to_be_checked()
    solution = page.locator(".paper .answer").first
    pw(solution).to_be_hidden()
    answers.check()
    pw(solution).to_be_visible()
    pw(page.get_by_role("button", name="Print", exact=True)).to_be_enabled()
    check_width(page)
    page.get_by_role("link", name="Return to activity").click()
    pw(page.locator(f"#{slide}")).to_be_visible()
    pw(page.locator(".stages [aria-current]")).to_have_text("Checkpoint")


def check_no_continue(page):
    pw(page.locator(".continue, [data-continue]")).to_have_count(0)
    label = re.compile(r"\b(?:Continue|Resume)\b", re.IGNORECASE)
    pw(page.get_by_text(label)).to_have_count(0)
    for role in ("button", "link"):
        pw(page.get_by_role(role, name=label)).to_have_count(0)


def outline(page, width, unit, pilot_title, measure):
    pilot = bool(pilot_title)
    notice = page.locator(".study-notice")
    pw(notice).to_contain_text("independently authored")
    pw(notice).to_contain_text("University of Illinois Urbana-Champaign (UIUC)")
    pw(page.locator("footer:visible")).to_contain_text("No university affiliation or endorsement")
    pw(page.locator(".toolbar button")).to_have_text(["Expand sections", "Close sections"])
    check_no_continue(page)
    title = pw(page.get_by_role("heading", level=1))
    title.to_have_count(1)
    if pilot:
        title.to_have_text(pilot_title)
        pw(page.locator('footer a[href="CREDITS.txt"]')).to_be_visible()
    if width < 768:
        # Keep the course title available to screen readers at compact widths.
        title.to_have_css("clip-path", "inset(50%)")
        title.to_have_css("position", "absolute")
    else:
        title.to_be_visible()
    check_width(page)
    row = f"#catalog details#{unit} > summary." + ("unit-title-row" if pilot else "unit")
    links = page.locator(f"#{unit} nav a")
    pw(links).to_have_text(ACTIVITIES)
    pw(links.first).to_have_attribute("data-to", "prelecture")
    toolbar = measure("toolbar", ".toolbar", "x y width height")
    catalog = measure("catalog", "#catalog", "x y width")
    notice_box = measure("notice", ".study-notice", "x width")
    expect(abs(catalog["y"] - toolbar["y"] - toolbar["height"]) < 1, "Gap above the outline")
    expect(notice_box["y"] >= catalog["y"] + catalog["height"], "Notice above the outline")
    section = measure("section", "#catalog > details > summary")
    heading = measure("unit", row, below=section)
    measure("unit links", f"#{unit} nav", "x width height", below=heading)
    sections = page.locator("#catalog > details")
    open_units = page.locator("#catalog details details[open]")
    expand = page.locator("[data-expand]" if pilot else "#expand")
    pw(page.locator("#catalog > details[open]")).to_have_count(1)
    pw(open_units).to_have_count(1)
    if sections.count() > 1:
        sections.nth(1).locator(":scope > summary").press("Enter")
        pw(page.locator("#catalog > details[open]")).to_have_count(2)
        pw(open_units).to_have_count(0)
        page.locator(row).press("Space")
    expand.click()
    pw(page.locator("#catalog > details[open]")).to_have_count(sections.count())
    pw(open_units).to_have_count(1)
    page.locator("[data-collapse]" if pilot else "#close").click()
    pw(open_units).to_have_count(0)
    pw(page.locator(row)).to_be_hidden()
    expand.click()
    pw(links.first).to_be_hidden()
    page.locator(row).click()
    links.first.click()


def prelecture(page, width, pilot, measure):
    stages = ACTIVITIES if pilot else ["Notes", *ACTIVITIES]
    pw(page.locator(".stages a[data-to]:visible")).to_have_text(stages)
    pw(page.locator(".stages [aria-current]")).to_have_text("Prelecture")
    check_width(page)
    player_controls(page, pilot)
    measure("layout", ".layout" if pilot else ".reader", "x y width")
    measure("content", ".layout > .content" if pilot else ".reader main")
    bar = measure("activity bar", ".activity-bar" if pilot else ".top", "x y width")
    heading = measure("heading", ".content > .heading" if pilot else ".reader h1", below=bar)
    tab = measure("tab", "article:visible " + (".tabline" if pilot else "h2"), below=heading)
    screen = "article:visible .film .player " + (".screen" if pilot else "video")
    # On phones, the title and tab may wrap onto different numbers of lines.
    measure("board", screen, "x y width height" if width >= 1200 else "x width height", below=tab)
    player = measure("player", "article:visible .film .player")
    controls = "article:visible .player " + (".controls" if pilot else ".playbar")
    measure("playback controls", controls, "x width height")
    nav = "article:visible " + (".lesson-nav" if pilot else "nav.step")
    measure("lesson navigation", nav, below=player)


def slide_list(page, width, pilot, measure):
    rail = "#slides" if pilot else "#topics"
    topics = page.locator(rail)
    menu = page.locator("[data-menu]" if pilot else ".menu")
    if width < 576:
        pw(topics).to_be_hidden()
        menu.click()
        pw(topics).to_be_visible()
        pw(topics).to_have_attribute("role", "dialog")
        pw(menu).to_have_attribute("aria-expanded", "true")
        pw(topics).to_have_attribute("aria-modal", "true")
    else:
        pw(menu).to_be_hidden()
    measure("rail", rail, "x y width height" if width < 576 else "x y width")
    header = "#slides .menu-head" if pilot else "#topics .heading"
    measure("rail header", header, "x y width height")
    measure("thumbnail", "#slides .thumbnail" if pilot else "#topics .thumb", "x y width height")
    if width < 576:
        page.keyboard.press("Escape")
        pw(topics).to_be_hidden()
        pw(topics).to_have_attribute("role", "navigation")
        pw(menu).to_be_focused()
        menu.click()
        topics.locator("[data-close]" if pilot else ".dismiss").click()
        pw(topics).to_be_hidden()
        pw(menu).to_have_attribute("aria-expanded", "false")
    elif not pilot and 1200 <= width < 1400:
        pw(page.locator(".reader")).to_have_css("width", "1140px")
        pw(page.locator(".reader main")).to_have_css("width", "792px")
        pw(topics).to_have_css("width", "300px")
        pw(topics.locator(".thumb").first).to_have_css("width", "60px")
        pw(topics.locator(".thumb").first).to_have_css("height", "48px")
    pw(topics).to_have_attribute("role", "navigation")


def course_navigation(page, width, unit="u01", pilot_title=None):
    """Measure both editions at the same steps, allowing different titles to wrap."""
    pilot = bool(pilot_title)
    layout = {}

    def measure(name, selector, fields="x width", *, below=None):
        element = page.locator(selector).first
        pw(element).to_be_visible()
        box = element.bounding_box()
        for field in fields.split():
            layout[f"{name} {field}"] = box[field]
        if below:
            layout[f"gap above {name}"] = box["y"] - below["y"] - below["height"]
        return box

    outline(page, width, unit, pilot_title, measure)
    prelecture(page, width, pilot, measure)
    slide_list(page, width, pilot, measure)
    assignment_menu(page, pilot)
    if pilot:
        pilot_worksheet(page)
    if not pilot:
        page.locator('.stages a[data-to="notes"]').click()
        pw(page.locator("#topic-1")).to_be_visible()
    elif unit == "unit-loading":
        page.locator("details.switcher > summary").click()
        page.locator('details.switcher a[data-to="prelecture"]').nth(1).click()
        page.locator('.stages a[data-to="notes"]').click()
        pw(page.locator("#slide-range")).to_be_visible()
    check_width(page)
    return layout


@contextmanager
def templates(browser, site):
    """Keep template pages, caches and learner sessions separate from the public site."""
    projects = Path(__file__).resolve().parents[1] / "examples" / "pilots"
    with TemporaryDirectory() as tmp, ExitStack() as servers:
        bases = {}
        for course, (_, _, exercise) in TEMPLATES.items():
            output = Path(tmp) / course
            compile_course(projects / course, output, strict=True, font=site / course / "assets")
            base = servers.enter_context(serve_template(output))
            bases[course] = base
            with session(browser, base) as context:
                page = context.new_page()
                page.goto(base)
                exercise(page)
        yield bases


def compare_courses(page, base, course, size, template_base):
    def measure_and_revisit(tab, *args):
        url = tab.url
        layout = course_navigation(tab, size[0], *args)
        # Revisit with the position saved by the preceding lesson.
        tab.goto(url)
        pw(tab.locator("#catalog")).to_be_visible()
        check_no_continue(tab)
        return layout

    href = f"{course}/"
    page.locator(f'main tbody a[href="{href}"]').click()
    pw(page).to_have_url(base + href)
    social_preview(page, href)
    full = measure_and_revisit(page)
    page.goto(base)

    unit, title, _ = TEMPLATES[course]
    with session(page.context.browser, template_base, size=size) as context:
        template = context.new_page()
        template.goto(template_base)
        pw(template).to_have_title(f"Course outline · {title}")
        pilot = measure_and_revisit(template, unit, title)
    for metric, expected in full.items():
        actual = pilot[metric]
        expect(
            abs(actual - expected) <= 4,
            f"{course} at {size[0]}px, {metric}: full {expected:.1f}px, template {actual:.1f}px",
        )


def social_preview(page, href=""):
    def meta(key):
        attribute = "property" if key.startswith("og:") else "name"
        return page.locator(f'head meta[{attribute}="{key}"]').get_attribute("content")

    home = "https://nuvrix1.github.io/course-workflow/"
    image = "social-preview.png"
    courses = tuple(CATALOG)
    if href:
        course = href.rstrip("/")
        image = f"previews/{course}.png"
        courses = (course,)
        title = page.get_by_role("heading", level=1).inner_text()
        pw(page).to_have_title(title if course in TEMPLATES else "Course outline · " + title)
    description = meta("description") or ""
    labels = [CATALOG[course] for course in courses]
    for phrase in ("Independently authored", "UIUC", *labels):
        expect(phrase in description, f"Missing {phrase!r} in description on {page.url}")
    expect(meta("og:type") == "website", "Wrong preview type")
    expect(meta("og:site_name") == "Course Workflow", "Wrong preview site name")
    expect(meta("og:url") == home + href, f"Wrong preview page URL on {page.url}")
    expect(meta("twitter:card") == "summary_large_image", "Expected a large preview")
    expect(meta("og:image:type") == "image/png", "Expected a PNG preview")
    expect((meta("og:image:width"), meta("og:image:height")) == ("1280", "640"), "Preview size")
    for prefix in ("og", "twitter"):
        expect(meta(f"{prefix}:image") == home + image, f"Wrong preview image on {page.url}")
        expect(meta(f"{prefix}:image:alt"), "Missing preview description")
        expect(meta(f"{prefix}:title") == page.title(), "Mismatched preview title")
        expect(meta(f"{prefix}:description") == description, "Mismatched description")


def compiled_courses(page, base):
    """Follow optional material, then try a partial calculation or a written proof."""
    for course, count in (("ece110", 14), ("math416", 10)):
        href = course + "/"
        page.locator(f'tbody a[href="{href}"]').click()
        social_preview(page, href)
        pw(page.locator("#catalog .unit")).to_have_count(count)
        check_width(page)
        pilot_check.follow(page.locator('#catalog .unit[open] a[data-to="prelecture"]'))
        player_controls(page, True)
        check_width(page)
        pilot_check.follow(page.locator('.stages a[data-to="notes"]'))
        model = page.locator('[data-model-unit="1"]')
        control = model.locator('input[type="range"]').first
        pw(control).to_be_visible()
        readings = model.locator("dl, .plot-values").first
        old = readings.inner_text()
        control.press("End")
        pw(readings).not_to_have_text(old)
        check_width(page)
        pilot_check.follow(page.locator('.stages a[href="u01-guide.html"]'))
        pw(page.locator("#slide-film-worked .film")).to_be_visible()
        check_width(page)
        if course == "ece110":
            pilot_check.retry(page, "solve", "The 2 kΩ resistor", "Both carry the same amount", "rule")
        else:
            pilot_check.follow(page.locator('.stages a[href="u01-proofs.html"]'))
            pw(page.locator("#part-proof-operations math").first).to_be_visible()
            check_width(page)
        pilot_check.follow(page.locator('.stages a[data-to="homework"]'))
        form = page.locator("form[data-question]")
        fields = form.locator("[data-field]")
        first = fields.first.locator("input")
        first.fill("24/4" if course == "ece110" else "-7")
        form.locator(".submit").click()
        pw(fields.first).to_have_attribute("data-result", "correct")
        pw(fields.last).to_have_attribute("data-result", "blank")
        pw(form.locator(".solution")).to_be_hidden()
        if course == "ece110":
            fields.last.locator("input").fill("2")
            form.locator(".submit").click()
            pw(form).to_have_attribute("data-grade", "correct")
        else:
            proof = "Triple the first equation. Then c + 4 = -3. Take y = t and x = 2t - 1."
            fields.last.locator("textarea").fill(proof)
            form.locator(".submit").click()
            pw(fields.last).to_have_attribute("data-result", "compare")
            pw(form.locator(".solution")).to_be_hidden()
            form.locator(".reveal").click()
        pw(form.locator(".solution")).to_be_visible()
        check_width(page)
        page.reload()
        pw(form.locator('[role="tab"]')).to_have_count(2)
        if course == "math416":
            pw(form.locator("textarea")).to_have_value(proof)
        page.goto(base)


def walk(browser, base, size, template_bases):
    with session(browser, base, size=size) as context:
        page = context.new_page()
        page.goto(base)
        social_preview(page)
        pw(page.locator(".intro")).to_contain_text("University of Illinois Urbana-Champaign (UIUC)")
        pw(page.locator(".intro")).to_contain_text("No university affiliation or endorsement")
        check_no_continue(page)
        check_width(page)
        course_list(page)
        compiled_courses(page, base)
        for course, template_base in template_bases.items():
            compare_courses(page, base, course, size, template_base)
        for section in ("offline", "authors"):
            page.locator(f'nav a[href="#{section}"]').click()
            pw(page.locator(f"#{section} a")).to_be_in_viewport()
        pw(page.locator("#offline a")).to_have_attribute(
            "href", "https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip"
        )
        course_links(page, base)


def offline_courses(browser, site):
    base = site.resolve().as_uri() + "/"
    with session(browser, base) as context:
        page = context.new_page()
        for key, label in CATALOG.items():
            page.goto(base + "index.html")
            page.locator("tbody").get_by_role("link", name=label, exact=True).click()
            pw(page).to_have_url(base + key + "/index.html")
            pw(page.locator("#catalog")).to_be_visible()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Directory created by tools/pages.py")
    args = parser.parse_args()
    if not (args.site / "index.html").is_file():
        parser.error("Expected a staged site")
    with serving(args.site) as base, sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True)
        try:
            offline_courses(browser, args.site)
            blocked_storage(browser, base)
            with templates(browser, args.site) as template_bases:
                for size in ((1280, 900), (390, 844), (320, 640)):
                    walk(browser, base, size, template_bases)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
