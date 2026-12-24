"""Exercise the Pages build under its project URL in isolated browser contexts."""

import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from browser_check import expect, session
from playwright.sync_api import expect as pw
from playwright.sync_api import sync_playwright

PREFIX = "/course-workflow/"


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
        return None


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


def animation(page):
    panel = page.locator("#follower")
    toggle = panel.locator(".play")
    slider = panel.get_by_role("slider")
    toggle.click()
    pw(slider).not_to_have_value("0")
    toggle.click()
    pw(toggle).to_have_attribute("aria-label", "Play voltage follower animation")

    def seek(t):
        slider.evaluate("(s,t) => { s.value=t; s.dispatchEvent(new Event('input')); }", t)

    seek(6)
    pw(panel.locator(".reading")).to_have_text("1 V")
    pw(panel.locator(".direct")).to_have_css("visibility", "visible")
    seek(14)
    pw(panel.locator(".feedback")).to_be_visible()
    pw(panel.locator(".output")).to_be_hidden()
    seek(20)
    pw(panel.locator(".reading")).to_have_text("2 V")
    pw(panel.locator(".output")).to_be_visible()
    pw(panel.locator("#caption")).to_contain_text("0.2 mA")
    panel.locator(".replay").click()
    pw(panel).to_have_attribute("data-stage", "direct")
    toggle.click()


def check_width(page):
    page.evaluate("document.fonts.ready")
    expect(
        page.evaluate("document.documentElement.scrollWidth <= innerWidth"),
        f"Horizontal overflow on {page.url}",
    )


def experiments(page, base):
    for link, topic in (
        ("ece210/pages/u14.html#topic-3", "#topic-3"),
        ("ece313/pages/u06.html#topic-7", "#topic-7"),
    ):
        page.locator(f'main a[href="{link}"]').click()
        pw(page).to_have_url(base + link)
        slider = page.locator(topic).get_by_role("slider")
        pw(slider).to_be_visible()
        initial = slider.input_value()
        slider.press("ArrowRight")
        pw(slider).not_to_have_value(initial)
        check_width(page)
        page.goto(base)


def course_navigation(page, width):
    """Keep the compact outline and the separate activity bar inside each lesson."""
    pw(page.locator(".toolbar button")).to_have_text(["Expand sections", "Close sections"])
    title = pw(page.locator(".toolbar h1"))
    if width < 768:
        title.to_be_hidden()
    else:
        title.to_be_visible()
    activities = ["Prelecture", "Checkpoint", "Homework"]
    pw(page.locator("#u01 nav a")).to_have_text(activities)
    page.locator('#u01 nav a[data-to="prelecture"]').click()
    pw(page.locator(".stages a[data-to]")).to_have_text(["Notes", *activities])
    topics = page.locator("#topics")
    if width < 576:
        pw(topics).to_be_hidden()
        page.locator(".menu").click()
        pw(topics).to_be_visible()
        page.keyboard.press("Escape")
        pw(topics).to_be_hidden()
    elif 1200 <= width < 1400:
        pw(page.locator(".reader")).to_have_css("width", "1140px")
        pw(page.locator(".reader main")).to_have_css("width", "792px")
        pw(topics).to_have_css("width", "300px")
        pw(topics.locator(".thumb").first).to_have_css("width", "60px")
        pw(topics.locator(".thumb").first).to_have_css("height", "48px")
    page.locator('.stages a[data-to="notes"]').click()
    pw(page.locator("#topic-1")).to_be_visible()


def walk(browser, base, size):
    with session(browser, base, size=size) as context:
        page = context.new_page()
        page.goto(base)
        pw(page.locator(".intro")).to_contain_text("University of Illinois Urbana-Champaign (UIUC)")
        pw(page.locator(".intro")).to_contain_text("No university affiliation or endorsement")
        check_width(page)
        animation(page)
        experiments(page, base)
        for section in ("offline", "authors"):
            page.locator(f'nav a[href="#{section}"]').click()
            pw(page.locator(f"#{section} a")).to_be_in_viewport()
        page.goto(base)
        for href in ("ece210/", "ece313/", "pilots/ece210/", "pilots/ece313/"):
            page.locator(f'main .actions a[href="{href}"]').click()
            pw(page).to_have_url(base + href)
            if href.startswith("pilots/"):
                pw(page.locator("h1")).to_contain_text("Independent study for UIUC")
                pw(page.locator('a[href="CREDITS.txt"]')).to_be_visible()
            else:
                pw(page.locator(".study-notice")).to_contain_text("independently authored")
                pw(page.locator("footer")).to_contain_text("No university affiliation or endorsement")
                check_width(page)
                course_navigation(page, size[0])
            check_width(page)
            page.goto(base)
        page.locator("#follower a").click()
        pw(page.locator("#slide-sensor .film")).to_be_visible()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Directory created by tools/pages.py")
    args = parser.parse_args()
    if not (args.site / "index.html").is_file():
        parser.error("Expected a staged site")
    with serving(args.site) as base, sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True)
        try:
            for size in ((1280, 900), (390, 844), (320, 640)):
                walk(browser, base, size)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
