"""Run a learner walkthrough in separate Playwright contexts for file and HTTP."""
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
    expect(page.locator(".unit")).to_have_count(14)
    check_no_continue(page)
    expect(page.locator("#catalog > details[open]")).to_have_count(1)
    expect(page.locator("#u01 nav")).to_be_visible()
    expect(page.locator("#u01 nav a")).to_have_text(["Prelecture", "Checkpoint", "Homework"])
    page.locator("#close").click()
    expect(page.locator("#catalog > details[open]")).to_have_count(0)
    expect(page.locator("#u01[open]")).to_have_count(0)
    page.locator("#expand").click()
    expect(page.locator("#catalog > details[open]")).to_have_count(5)
    page.locator("#u01 .unit").click()
    page.locator("#u01 nav").get_by_role("link", name="Prelecture").click()
    expect(page.locator("#slide-start")).to_be_visible()


def wait_position(page, seconds):
    page.wait_for_function("""t => {
        const v = document.querySelector('article:not([hidden]) video');
        return v && v.readyState >= 1 && !v.seeking && v.paused && Math.abs(v.currentTime - t) < 0.1;
    }""", arg=seconds)


def check_player(page):
    """Exercise the controls, timed captions, preference storage and transcript."""
    article = page.locator("#slide-start")
    video = article.locator("video")
    wait_position(page, 0)
    assert video.evaluate("""v => v.textTracks.length === 1 &&
        v.textTracks[0].language === 'en' && v.textTracks[0].mode === 'hidden' &&
        v.textTracks[0].cues.length > 1""")
    article.get_by_role("button", name="Play", exact=True).click()
    captions = article.locator(".captions")
    expect(captions).to_contain_text("A battery lights this lamp.")
    article.get_by_role("button", name="Pause", exact=True).click()
    cc = article.get_by_role("button", name="Captions", exact=True)
    cc.hover()
    article.get_by_role("button", name="captions off", exact=True).click()
    expect(captions).to_have_text("")
    cc.press("ArrowUp")
    article.get_by_role("button", name="English", exact=True).click()
    expect(captions).to_contain_text("A battery lights this lamp.")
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
    expect(page.locator("#slide-1 .pause")).to_be_checked()
    expect(page.locator("#slide-1 video")).to_have_js_property("playbackRate", 1.25)


def submit(form):
    form.locator(".actions button[type=submit]").click()


def check_sensor(page, origin, video):
    """Try an unloaded reading and the total divider resistance before solving."""
    page.goto(origin + "pages/u03.html#check-1")
    meter = page.locator("#check-1-1")
    meter.locator('input[value="1"]').check()
    submit(meter)
    expect(meter.locator(".guidance")).to_contain_text("internal resistor")
    expect(meter.locator(".solution")).to_be_hidden()
    meter.locator('input[value="0"]').check()
    submit(meter)
    expect(meter.locator(".solution")).to_be_visible()

    page.locator('.stages a[data-to="homework"]').click()
    form = page.locator("#try")
    answer = form.locator(".number input")
    answer.fill("3/0.2")
    submit(form)
    expect(form.locator(".guidance")).to_contain_text("entire divider")
    expect(form.locator(".solution")).to_be_hidden()
    form.locator("[data-hint]").click()
    form.locator('.reviews a[href*="?at="]').click()
    expect(page.locator("#slide-gain")).to_be_visible()
    if video:
        wait_position(page, 26.44)
    page.locator("#review-return").click()
    expect(answer).to_have_value("3/0.2")
    answer.fill("12")
    submit(form)
    expect(form.locator(".solution")).to_be_visible()
    form.locator("[role=tab]").last.click()
    expect(form.locator(".solution")).to_be_hidden()
    expect(form.locator(".guidance")).to_contain_text("entire divider")


def check_practice(page, video):
    page.locator('#topics a[href="#slide-2"]').click()
    form = page.locator("#q-2")
    first = form.locator(".choice input").nth(0)
    second = form.locator(".choice input").nth(1)
    solution = form.locator(".solution")
    form.locator(".figure").click()
    expect(page.locator("dialog#zoom")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("dialog#zoom")).to_be_hidden()
    first.check()
    submit(form)
    expect(form.locator(".incorrect")).to_be_visible()
    expect(solution).to_be_hidden()
    form.locator("[data-solution]").click()
    expect(solution).to_contain_text("+4 V")
    form.locator("[data-solution]").click()
    expect(solution).to_be_hidden()
    form.locator("[data-hint]").click()
    expect(form.locator(".hint")).to_be_visible()
    if video:
        form.locator('.reviews a[href*="?at="]').click()
        expect(page.locator("#slide-1")).to_be_visible()
        wait_position(page, 34.52)
        page.locator("#slide-1 .step .next").click()
    expect(first).to_be_checked()
    second.check()
    expect(form.locator(".feedback")).to_be_hidden()
    expect(solution).to_be_hidden()
    submit(form)
    expect(solution).to_be_visible()
    page.reload()
    expect(second).to_be_checked()
    expect(solution).to_be_visible()
    tabs = form.locator(".attempts [role=tab]")
    expect(tabs).to_have_count(2)
    expect(tabs.first).to_have_attribute("data-grade", "correct")
    tabs.last.click()
    expect(tabs.last).to_have_attribute("aria-selected", "true")
    expect(solution).to_be_hidden()
    form.locator("[data-solution]").click()
    expect(form.locator(".mistake")).to_be_visible()
    expect(form.locator(".mistake")).to_contain_text("black lead")
    expect(second).to_be_checked()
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
    first.locator(".choice input").nth(2).check()
    submit(first)
    expect(block.locator(".parts a").first).to_have_attribute("data-grade", "correct")
    block.locator(".reasoning summary").click()
    note = block.locator(".reasoning textarea")
    note.fill("The battery absorbs power when the current enters its positive terminal.")
    expect(first.locator(".solution")).to_be_visible()
    page.locator('#topics a[href="#print-checkpoint"]').click()
    expect(page.locator("article[data-stage=checkpoint]:visible")).to_have_count(3)
    expect(note).to_be_hidden()
    expect(first.locator(".choice input").nth(2)).to_be_hidden()
    keys = page.locator("#print-checkpoint .answer-key:visible")
    expect(keys).to_have_count(0)
    page.locator("#answers").check()
    expect(page.locator("body.answers")).to_have_count(1)
    expect(keys).to_have_count(6)
    expect(note).to_be_hidden()
    page.locator("#answers").uncheck()
    expect(page.locator("body.answers")).to_have_count(0)
    page.locator("#return").click()
    expect(page.locator("article[data-stage=checkpoint]:visible")).to_have_count(1)
    expect(note).to_have_value("The battery absorbs power when the current enters its positive terminal.")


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
    topics.locator('a[href="#guided"]').click()
    expect(topics).to_be_hidden()
    expect(menu).to_have_attribute("aria-expanded", "false")
    steps = page.locator("#guided form")
    expect(steps.nth(1)).to_be_hidden()
    steps.first.locator(".choice input").first.check()
    submit(steps.first)
    expect(steps.nth(1)).to_be_visible()
    page.locator("#guided .parts a").last.click()
    expect(steps.last).to_be_visible()
    menu.click()
    topics.locator('a[href="#challenge"]').click()
    form = page.locator("#try")
    answer = form.locator(".number input")
    answer.fill("1/0")
    answer.press("Enter")
    expect(form.locator(".feedback")).to_contain_text("Enter a number")
    expect(form.locator(".attempts")).to_be_hidden()
    answer.fill("-9/2")
    page.reload()
    expect(answer).to_have_value("-9/2")
    answer.press("Enter")
    expect(form.locator(".solution")).to_contain_text("-4.5 J")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    for link, key_count in [("#worksheet", 0), ("#worked-solution", 1)]:
        page.locator(link).click()
        expect(page.locator("article:visible")).to_have_count(1)
        expect(page.locator("#answers")).to_be_visible()
        expect(page.locator(".answer-key:visible")).to_have_count(key_count)
        expect(answer).to_be_hidden()
        page.locator("#return").click()
        expect(answer).to_have_value("-9/2")

    page.locator('.stages a[data-to="notes"]').click()
    expect(page.locator("article[data-stage=notes]:visible")).to_have_count(5)
    demo = page.locator('[data-demonstration="u01"]')
    expect(demo.locator("svg")).to_be_visible()
    demo.get_by_role("button", name="Reverse").click()
    expect(demo.get_by_role("slider")).to_have_value("-12")
    expect(demo.locator("dd")).to_have_text(["−8 V", "−2 mA", "16 mW"])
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
            response = context.request.get(origin + "media/u01-start.mp4", headers={"Range": "bytes=32-63"})
            assert response.status == 206 and response.headers["content-range"].startswith("bytes 32-63/")
            assert len(response.body()) == 32
            for name in ("LICENSE", "LICENSE-content.txt"):
                assert context.request.get(origin + name).body() == (ROOT / name).read_bytes()
            assert context.request.get(origin + "source/units.json").status == 404
        page.goto(origin + "index.html")
        check_outline(page)
        if fallback:
            expect(page.locator("#slide-start .film")).to_contain_text("H.264")
            expect(page.locator("#slide-start .transcript li").first).to_be_visible()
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
        expect(page.locator("#try .number input")).to_have_value("-9/2")
        check_sensor(page, origin, not fallback)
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
            wait_position(page, 19.6)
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
