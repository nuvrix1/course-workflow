"""Exercise the probability course in separate Playwright contexts for file and HTTP."""
import argparse
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def loopback():
    cmd = [sys.executable, "-B", str(ROOT / "serve.py"), "--port", "0"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
        try:
            address = server.stdout.readline().strip()
            if not address.startswith("http://127.0.0.1:"):
                raise RuntimeError("Could not start the local course server")
            yield address
        finally:
            server.terminate()


def check_no_continue(page):
    expect(page.locator(".continue, [data-continue]")).to_have_count(0)
    expect(page.locator('a, button').filter(has_text="Continue")).to_have_count(0)


def check_outline(page):
    expect(page.locator('input[type="search"], input[role="searchbox"]')).to_have_count(0)
    expect(page.locator(".unit")).to_have_count(11)
    check_no_continue(page)
    expect(page.locator("#catalog > details[open]")).to_have_count(1)
    expect(page.locator("#u01 nav")).to_be_visible()
    expect(page.locator("#u01 nav a")).to_have_text(["Prelecture", "Checkpoint", "Homework"])
    page.locator("#close").click()
    expect(page.locator("#catalog > details[open]")).to_have_count(0)
    expect(page.locator("#u01[open]")).to_have_count(0)
    page.locator("#expand").click()
    expect(page.locator("#catalog > details[open]")).to_have_count(4)
    page.locator("#u01 .unit").click()
    page.locator("#u01 nav").get_by_role("link", name="Prelecture").click()
    expect(page.locator("#slide-overview")).to_be_visible()


def wait_position(page, seconds):
    page.wait_for_function("""t => {
        const v = document.querySelector('article:not([hidden]) video');
        return v && v.readyState >= 1 && !v.seeking && v.paused && Math.abs(v.currentTime - t) < 0.1;
    }""", arg=seconds)


def check_player(page):
    """Exercise the controls, timed captions, preference storage and transcript."""
    article = page.locator("#slide-overview")
    video = article.locator("video")
    wait_position(page, 0)
    assert video.evaluate("""v => v.textTracks.length === 1 &&
        v.textTracks[0].language === 'en' && v.textTracks[0].mode === 'hidden' &&
        v.textTracks[0].cues.length > 1""")
    article.get_by_role("button", name="Play", exact=True).click()
    captions = article.locator(".captions")
    expect(captions).to_contain_text("A controller has four lamps.")
    article.get_by_role("button", name="Pause", exact=True).click()
    cc = article.get_by_role("button", name="Captions", exact=True)
    cc.hover()
    article.get_by_role("button", name="captions off", exact=True).click()
    expect(captions).to_have_text("")
    cc.press("ArrowUp")
    article.get_by_role("button", name="English", exact=True).click()
    expect(captions).to_contain_text("A controller has four lamps.")
    rate = article.get_by_role("button", name="Playback Rate")
    rate.click()
    expect(video).to_have_js_property("playbackRate", 1.25)
    rate.press("Escape")
    for speed in (1.5, 1.75, 2, 0.5, 0.75, 1, 1.25):
        rate.press("Enter")
        expect(video).to_have_js_property("playbackRate", speed)
    if page.evaluate("document.fullscreenEnabled"):
        size = page.viewport_size
        page.set_viewport_size({"width": 844, "height": 390})
        two_lines = video.evaluate(r"""v => {
            const cue = Array.from(v.textTracks[0].cues).find(c => c.text.includes('\n'));
            v.currentTime = (cue.startTime + cue.endTime) / 2;
            return cue.text;
        }""")
        expect(captions).to_have_text(two_lines)
        article.get_by_role("button", name="Enter fullscreen").click()
        expect(article.get_by_role("button", name="Exit fullscreen")).to_be_visible()
        assert article.evaluate("""a => {
            const box = s => a.querySelector(s).getBoundingClientRect();
            const text = box('.captions span');
            return text.height > 0 && text.bottom <= box('.playbar input').top &&
                box('.playbar').bottom <= innerHeight + 1;
        }""")
        article.get_by_role("button", name="Exit fullscreen").click()
        expect(article.get_by_role("button", name="Enter fullscreen")).to_be_visible()
        page.set_viewport_size(size)

    article.locator(".transcript summary").click()
    second = article.locator("li[data-ms]").nth(1)
    at = int(second.get_attribute("data-ms")) / 1000
    second.locator(".seek").click()
    wait_position(page, at)
    expect(article.locator(".play")).to_be_focused()
    article.get_by_role("slider", name="Seek").press("ArrowRight")
    wait_position(page, at + 5)
    article.locator(".play").click()
    second.locator(".seek").click()
    expect(article.locator(".play")).to_be_focused()
    expect(video).to_have_js_property("paused", False)
    article.locator(".play").press("c")
    article.locator(".pause").check()
    article.locator(".step .next").click()
    expect(video).to_have_js_property("paused", True)
    next_cc = page.locator("article:visible .cc button").first
    next_cc.press("ArrowUp")
    expect(page.get_by_role("button", name="captions off")).to_have_attribute("aria-pressed", "true")
    page.get_by_role("button", name="English", exact=True).click()
    expect(page.locator("#slide-spaces .pause")).to_be_checked()
    expect(page.locator("#slide-spaces video")).to_have_js_property("playbackRate", 1.25)


def submit(form):
    form.locator(".actions button[type=submit]").click()


def check_practice(page, video):
    page.locator('#topics a[href="#slide-q-spaces"]').click()
    form = page.locator("#q-spaces")
    wrong = form.locator(".choice input").nth(0)
    right = form.locator(".choice input").nth(2)
    solution = form.locator(".solution")
    form.locator(".figure").click()
    expect(page.locator("dialog#zoom")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("dialog#zoom")).to_be_hidden()
    wrong.check()
    submit(form)
    expect(form.locator(".incorrect")).to_be_visible()
    expect(solution).to_be_hidden()
    form.locator("[data-solution]").click()
    expect(solution).to_contain_text("Three patterns qualify.")
    form.locator("[data-solution]").click()
    expect(solution).to_be_hidden()
    form.locator("[data-hint]").click()
    expect(form.locator(".hint")).to_be_visible()
    if video:
        form.locator('.reviews a[href*="?at="]').click()
        expect(page.locator("#slide-spaces")).to_be_visible()
        wait_position(page, 52.35)
        back = page.locator("#review-return")
        expect(back).to_have_attribute("href", "u01.html#q-spaces")
        back.click()
        expect(form).to_be_visible()
    expect(wrong).to_be_checked()
    right.check()
    expect(form.locator(".feedback")).to_be_hidden()
    expect(solution).to_be_hidden()
    submit(form)
    expect(solution).to_be_visible()
    page.reload()
    expect(right).to_be_checked()
    expect(solution).to_be_visible()
    tabs = form.locator(".attempts [role=tab]")
    expect(tabs).to_have_count(2)
    expect(tabs.first).to_have_attribute("data-grade", "correct")
    tabs.last.click()
    expect(tabs.last).to_have_attribute("aria-selected", "true")
    expect(solution).to_be_hidden()
    form.locator("[data-solution]").click()
    expect(form.locator(".mistake")).to_be_visible()
    expect(form.locator(".mistake")).to_contain_text("single lit lamp")
    expect(right).to_be_checked()
    tabs.last.press("ArrowLeft")
    expect(tabs.first).to_have_attribute("aria-selected", "true")
    expect(solution).to_be_visible()


def check_checkpoint(page):
    assignments = page.locator('.switch button[aria-label="Assignments"]')
    assignments.click()
    expect(page.locator("#assignments")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#assignments")).to_be_hidden()
    page.locator('.stages a[data-to="checkpoint"]').click()
    block = page.locator("#check-1")
    expect(block).to_be_visible()
    first = block.locator("form").first
    first.locator(".choice input").nth(0).check()
    submit(first)
    expect(block.locator(".parts a").first).to_have_attribute("data-grade", "correct")
    first.locator(".reasoning summary").click()
    note = first.locator(".reasoning textarea")
    note.fill("Three of the four equally likely patterns turn the display green.")
    expect(first.locator(".solution")).to_be_visible()
    page.locator('#topics a[href="#print-checkpoint"]').click()
    expect(page.locator("article[data-stage=checkpoint]:visible")).to_have_count(4)
    expect(note).to_be_hidden()
    expect(first.locator(".choice input").nth(0)).to_be_hidden()
    keys = page.locator("#print-checkpoint .answer-key:visible")
    expect(keys).to_have_count(0)
    page.locator("#answers").check()
    expect(page.locator("body.answers")).to_have_count(1)
    expect(keys).to_have_count(7)
    expect(note).to_be_hidden()
    page.locator("#answers").uncheck()
    expect(page.locator("body.answers")).to_have_count(0)
    page.locator("#return").click()
    expect(page.locator("article[data-stage=checkpoint]:visible")).to_have_count(1)
    expect(note).to_have_value("Three of the four equally likely patterns turn the display green.")


def check_normal_lookup(page, origin):
    # Use the displayed cutoff to solve the exercises, including the scale changes.
    for unit, step, tail, expression in [
        (6, 4, "0.10", "30+1.5*"),
        (6, 5, "0.06", "3*"),
        (11, 3, "0.01", ""),
    ]:
        page.goto(origin + f"pages/u{unit:02}.html#step-2-{step}")
        panel = page.locator("#guided-2 > details.explore")
        if not panel.evaluate("p => p.open"):
            panel.locator("summary").first.click()
        cutoff = panel.get_by_role("spinbutton", name="Cutoff z")
        right = panel.get_by_role("spinbutton", name="Upper tail")
        right.fill(tail)
        right.press("Enter")
        expect(right).to_have_value(tail)
        form = page.locator(f"#step-2-{step}")
        expect(form.locator("[role=tab]")).to_have_count(0)
        form.locator(".number input").fill(expression + cutoff.input_value())
        submit(form)
        expect(form.locator(".solution")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    left = panel.get_by_role("spinbutton", name="Cumulative")
    left.fill("0")
    expect(left).to_have_attribute("aria-invalid", "true")
    left.fill("0.99")
    expect(panel.locator(".prob-error")).to_be_hidden()
    assert abs(float(cutoff.input_value()) - 2.326347874) < 1e-8
    expect(right).to_have_value("0.01")
    right.fill("0.00001")
    assert abs(float(cutoff.input_value()) - 4.264890794) < 1e-8
    expect(panel.locator("figcaption")).to_contain_text("outside")
    cutoff.fill("1.5")
    assert abs(float(right.input_value()) - 0.066807201) < 1e-8
    panel.get_by_text("Standard normal table", exact=True).click()
    panel.get_by_role("button", name="Φ(1.50)").press("ArrowRight")
    expect(cutoff).to_have_value("1.51")


def check_phone(page):
    page.set_viewport_size({"width": 360, "height": 740})
    menu = page.locator(".menu")
    topics = page.locator("#topics")
    expect(topics).to_be_hidden()
    menu.click()
    expect(page.locator("#topics.open")).to_be_visible()
    page.keyboard.press("Escape")
    expect(menu).to_be_focused()
    page.locator('.stages a[data-to="homework"]').click()
    menu.click()
    topics.locator('a[href="#guided-1"]').click()
    expect(topics).to_be_hidden()
    expect(menu).to_have_attribute("aria-expanded", "false")
    steps = page.locator("#guided-1 form")
    expect(steps.nth(1)).to_be_hidden()
    steps.first.locator("[data-hint]").click()
    probe = steps.first.locator(".hint .probe").first
    probe.get_by_role("button", name="Each student’s seat", exact=True).click()
    detail = probe.locator(".reply:visible .probe").first
    expect(detail).to_contain_text("Who occupies seat 2")
    detail.get_by_role("button", name="Bo", exact=True).click()
    expect(detail.locator(".reply:visible")).to_contain_text("The first coordinate")
    expect(steps.nth(1)).to_be_hidden()
    steps.first.locator(".choice input").first.check()
    submit(steps.first)
    expect(steps.nth(1)).to_be_visible()
    steps.nth(1).locator(".number input").fill("4")
    submit(steps.nth(1))
    expect(steps.nth(1).locator(".incorrect .guidance")).to_contain_text("neighboring seat pairs")
    expect(steps.nth(1).locator(".solution")).to_be_hidden()
    expect(steps.nth(2)).to_be_hidden()
    steps.nth(1).locator("[data-hint]").click()
    steps.nth(1).get_by_text("Move Ari along the row", exact=True).click()
    seats = steps.nth(1).locator('[data-experiment="guide-seats"]')
    expect(seats.locator("dd")).to_have_text("1")
    seats.get_by_role("slider", name="Ari’s seat").press("ArrowRight")
    expect(seats.locator("dd")).to_have_text("2")
    expect(steps.nth(2)).to_be_hidden()
    steps.nth(1).locator(".number input").fill("2^3")
    submit(steps.nth(1))
    expect(steps.nth(1).locator(".solution")).to_be_visible()
    page.locator("#guided-1 .parts a").last.click()
    expect(steps.last).to_be_visible()
    # Each exercise sequence has an independent progression.
    menu.click()
    topics.locator('a[href="#guided-2"]').click()
    expect(page.locator("#step-2-1")).to_be_visible()
    expect(page.locator("#step-2-2")).to_be_hidden()
    menu.click()
    topics.locator('a[href="#challenge"]').click()
    form = page.locator("#try-1")
    answer = form.locator(".number input")
    answer.fill("1/0")
    answer.press("Enter")
    expect(form.locator(".feedback")).to_contain_text("Enter a number")
    expect(form.locator(".attempts")).to_be_hidden()
    groups = "choose(10,4)"
    answer.fill(groups)
    page.reload()
    expect(answer).to_have_value(groups)
    answer.press("Enter")
    expect(form.locator(".solution")).to_be_visible()
    expect(form.locator(".solution")).to_contain_text("210")
    for i, value in [(2, "13/14"), (3, "3/14")]:
        part = page.locator(f"#try-{i}")
        part.locator(".number input").fill(value)
        submit(part)
        expect(part.locator(".solution")).to_be_visible()
    expect(page.locator('#challenge .parts [data-grade="correct"]')).to_have_count(3)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for link, key_count in [("#worksheet", 0), ("#worked-solution", 3)]:
        page.locator(link).click()
        expect(page.locator("article:visible")).to_have_count(1)
        expect(page.locator("#answers")).to_be_visible()
        expect(page.locator(".answer-key:visible")).to_have_count(key_count)
        expect(answer).to_be_hidden()
        page.locator("#return").click()
        expect(answer).to_have_value(groups)

    page.locator('.stages a[data-to="notes"]').click()
    expect(page.locator("#topic-1")).to_be_visible()
    expect(page.locator("article[data-stage=notes][hidden]")).to_have_count(0)
    demo = page.locator('[data-experiment="events"]')
    expect(demo.locator("svg")).to_be_visible()
    cutoff = demo.get_by_role("slider", name="Sum cutoff")
    expect(cutoff).to_have_value("5")
    expect(demo.locator("dd").nth(2)).to_have_text("4/16")
    cutoff.press("ArrowRight")
    expect(cutoff).to_have_value("6")
    expect(demo.locator("dd").nth(2)).to_have_text("6/16")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def walkthrough(browser, origin, fallback):
    context = browser.new_context(viewport={"width": 1280, "height": 840}, service_workers="block")
    errors = []
    try:
        page = context.new_page()
        page.set_default_timeout(10000)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
        # Some engines use in-memory blob URLs while decoding local diagrams.
        page.on("request", lambda r: errors.append(r.url) if not r.url.startswith((origin, "blob:")) else None)
        if origin.startswith("http:"):
            response = context.request.get(origin + "media/u01-overview.mp4", headers={"Range": "bytes=32-63"})
            assert response.status == 206 and response.headers["content-range"].startswith("bytes 32-63/")
            assert len(response.body()) == 32
            for name in ("LICENSE", "LICENSE-content.txt"):
                assert context.request.get(origin + name).body() == (ROOT / name).read_bytes()
            assert context.request.get(origin + "source/films.json").status == 404
        page.goto(origin + "index.html")
        check_outline(page)
        if fallback:
            expect(page.locator("#slide-overview .film")).to_contain_text("H.264")
            expect(page.locator("#slide-overview .transcript li").first).to_be_visible()
        else:
            check_player(page)
        check_practice(page, not fallback)
        check_checkpoint(page)
        check_phone(page)
        page.locator("a.outline").click()
        expect(page.locator("#u01 nav")).to_be_visible()
        check_no_continue(page)
        if origin.startswith("http:"):  # Cross-file storage policies differ among browsers.
            assert page.evaluate("CourseStorage.read('last').slide") == "topic-1"
        page.locator('#u01 nav a[data-to="homework"]').click()
        expect(page.locator("#try-1 .number input")).to_have_value("choose(10,4)")
        check_normal_lookup(page, origin)
        assert not errors, errors
    finally:
        context.close()


def check_storage(browser, origin, fallback):
    url = origin + "pages/u01.html#check-1"
    with browser.new_context(service_workers="block") as context:
        context.add_init_script("""for (const key of ["localStorage", "sessionStorage"]) {
            Object.defineProperty(window, key, {get() {throw new DOMException("Blocked","SecurityError")}});
        }""")
        page = context.new_page()
        page.goto(url)
        form = page.locator("#check-1-1")
        form.locator(".choice input").first.check()
        submit(form)
        form.locator(".reasoning summary").click()
        note = form.locator("textarea")
        note.fill("A draft before the review.")
        expect(page.locator("#storage-error")).to_be_visible()
        form.locator("[data-hint]").click()
        form.locator('.reviews a[href*="?at="]').click()
        if not fallback:
            wait_position(page, 52.35)
        page.locator("#review-return").click()
        expect(note).to_have_value("A draft before the review.")
        expect(form.locator("[role=tab]")).to_have_count(1)
        expect(page.locator("#storage-error")).to_have_count(1)

    with browser.new_context(service_workers="block") as context:
        first, second = context.new_page(), context.new_page()
        first.goto(url)
        # Both tabs start with the same attempt from an earlier edition.
        first.evaluate("""CourseStorage.save("u01.check-1-1", {answer:"1", checked:true,
            attempts:[{answer:"1", correct:false, time:1000}]})""")
        first.reload()
        second.goto(url)
        forms = [page.locator("#check-1-1") for page in (first, second)]
        for index, form in enumerate(forms):
            form.locator(".choice input").nth(index).check()
            submit(form)
        first.reload()
        expect(forms[0].locator("[role=tab]")).to_have_text(["B", "A", "B"])
        expect(first.locator("#storage-error")).to_have_count(0)
        forms[1].evaluate("form => {for (let i=0; i<21; i++) form.requestSubmit()}")
        first.reload()
        expect(forms[0].locator("[role=tab]")).to_have_count(20)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--browser", choices=["chromium", "firefox", "webkit"], default="chromium")
    cli.add_argument("--fallback", action="store_true",
                     help="Require the transcript fallback on a browser without H.264 instead of playback")
    args = cli.parse_args()
    with loopback() as address, sync_playwright() as pw:
        browser = getattr(pw, args.browser).launch(headless=True)
        try:
            for origin in (ROOT.as_uri() + "/", address):
                walkthrough(browser, origin, args.fallback)
                check_storage(browser, origin, args.fallback)
                print(args.browser, origin.split(":")[0], "transcript fallback" if args.fallback else "playback")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
