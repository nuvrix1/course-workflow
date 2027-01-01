"""Walk the two silent engineering pilots over loopback in fresh browser contexts."""

import argparse
import json
from pathlib import Path

from browser_check import expect, serving, session
from learner_check import ms, seek
from playwright.sync_api import expect as pw
from playwright.sync_api import sync_playwright


def follow(link):
    link.click()
    # Deferred scripts restore drafts before the first learner interaction.
    link.page.wait_for_load_state("domcontentloaded")


def prediction(page, question, answer):
    """Exercise the real automatic pause just before the next cue."""
    film = page.locator("article:visible .film")
    timeline = json.loads(film.get_attribute("data-film"))
    hold = next(c for c in timeline["cues"] if c["predict"])
    expect(film.locator("audio").count() == 0, "Expected a silent pilot")
    film.locator(".pause-idea").check()
    seek(film, hold["end"] - 500)
    film.locator(".play").click()
    pw(film.locator(".play")).to_have_attribute("aria-label", "Play")
    expect(hold["end"] - 15 < ms(film) < hold["end"], "Missed the prediction stop")
    caption = film.locator(".caption span")
    pw(caption).to_be_visible()
    pw(caption).to_have_text(question)
    pw(film.locator(f'[data-ink="{answer}"]')).to_have_attribute("opacity", "0")
    film.locator(".cc").click()
    pw(caption).to_have_text("")
    film.locator(".cc").click()
    pw(caption).to_have_text(question)


def engineering_player(page):
    """Check touch speed and the usable fullscreen height after course zoom."""
    film = page.locator("article:visible .film")
    speed = film.locator(".speed")
    for value in ("1.25", "1.5", "1.75", "2", "0.5", "0.75", "1"):
        speed.dispatch_event("pointerdown", {"pointerType": "touch"})
        speed.dispatch_event("click", {"detail": 1})
        pw(speed).to_have_text(value + "x")
        pw(speed).to_have_attribute("aria-expanded", "false")
    if not page.evaluate("document.fullscreenEnabled"):
        return
    size = page.viewport_size
    page.set_viewport_size({"width": 844, "height": 390})
    for _ in range(5):
        page.keyboard.press("Control+=")
    full = film.locator(".full")
    full.click()
    pw(full).to_have_attribute("aria-label", "Exit fullscreen")
    expect(film.evaluate("""f => {
        const box = s => f.querySelector(s).getBoundingClientRect();
        const board = box('.screen'), controls = box('.controls');
        return board.top >= -1 && board.bottom <= controls.top &&
            controls.bottom <= innerHeight + 1;
    }"""), "Zoom clipped the fullscreen player")
    full.click()
    pw(full).to_have_attribute("aria-label", "Enter fullscreen")
    page.keyboard.press("Control+0")
    page.set_viewport_size(size)


def retry(page, part, wrong, correct, cue):
    follow(page.locator(".stages").get_by_role("link", name="Checkpoint", exact=True))
    form = page.locator(f"#part-{part}")
    first = form.get_by_role("radio", name=wrong, exact=True)
    first.check()
    form.locator(".submit").click()
    pw(form).to_have_attribute("data-grade", "wrong")
    pw(form.locator(".diagnostic")).to_be_visible()
    pw(form.locator(".solution")).to_be_hidden()
    form.locator(".hint summary").click()
    follow(form.locator(".review-links a"))
    pw(page.locator(f'[data-cue="{cue}"]')).to_have_attribute("aria-current", "time")
    follow(page.locator(".back"))
    pw(first).to_be_checked()
    form.get_by_role("radio", name=correct, exact=True).check()
    form.locator(".submit").click()
    pw(form).to_have_attribute("data-grade", "correct")
    page.reload()
    pw(form).to_have_attribute("data-grade", "correct")
    pw(form.locator('[role="tab"]')).to_have_count(2)


def circuits(page):
    follow(page.locator('a[href="pages/meter.html"]'))
    engineering_player(page)
    prediction(page, "What voltage will it read?", "reading")
    # In SVG drawing order both polarity marks must follow the opaque source circle.
    for polarity, sign in (("positive", "+"), ("negative", "−")):
        mark = page.locator(f'[data-ink="source"] ~ [data-ink="{polarity}"]')
        pw(mark).to_have_attribute("opacity", "1")
        pw(mark).to_have_text(sign)
    retry(page, "direct", "2 V", "1 V", "divide")
    follow(page.locator(".unit-title"))
    page.locator("#unit-gain > summary").click()
    follow(page.locator('a[href="pages/gain.html"]'))
    prediction(page, "Will the output rise or fall?", "value")
    follow(page.locator(".stages").get_by_role("link", name="Notes", exact=True))
    pw(page.locator("#slide-model")).to_be_visible()
    pw(page.locator("#slide-range")).to_be_visible()
    readings = page.locator("[data-reading]")
    pw(readings).to_have_text(["6 kΩ", "0.5 V"])
    slider = page.get_by_role("slider", name="Ground resistor")
    slider.press("ArrowRight")
    slider.press("ArrowRight")
    pw(readings).to_have_text(["12 kΩ", "0.6 V"])
    page.locator(".lab-data summary").click()
    # At 0.6 V the two branch currents should add up to the current limit.
    pw(page.locator(".lab-data tr").nth(7).locator("td")).to_have_text(["0.6", "0.75", "0.75"])


def probability(page):
    follow(page.locator('a[href="pages/patterns.html"]'))
    prediction(page, "Are its three readings equally likely?", "chance")
    retry(page, "on", "2/3", "3/4", "group")
    follow(page.locator(".stages").get_by_role("link", name="Homework", exact=True))
    for part, answer in (("uniform", "3/8"), ("weighted", "3/14")):
        form = page.locator(f"#part-{part}")
        form.locator("input").fill(answer)
        form.locator(".submit").click()
        pw(form).to_have_attribute("data-grade", "correct")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ece210", type=Path, help="Built ECE 210 pilot directory")
    parser.add_argument("ece313", type=Path, help="Built ECE 313 pilot directory")
    parser.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = parser.parse_args()
    with sync_playwright() as driver:
        browser = getattr(driver, args.engine).launch(headless=True)
        try:
            for site, walk in ((args.ece210, circuits), (args.ece313, probability)):
                with serving(site) as base, session(browser, base) as context:
                    page = context.new_page()
                    page.goto(base + "index.html")
                    walk(page)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
