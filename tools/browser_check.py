"""Exercise a local course in fresh headless contexts without screenshots or video."""

import argparse
import json
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from courseflow.checks import inventory
from courseflow.server import server

SIZES = [(1366, 900), (1024, 768), (768, 1024), (667, 375), (390, 844), (320, 568)]


def expect(condition, explanation):
    if not condition:
        raise AssertionError(explanation)


def until(predicate, message, seconds=5):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.04)
    raise AssertionError(message)


@contextmanager
def serving(root):
    with server(root, 0) as http:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}/"
        finally:
            http.shutdown()
            worker.join()


@contextmanager
def session(browser, base, *, size=(1366, 900)):
    """Allow only the tested file tree or the test's own loopback server."""
    problems = []
    ctx = browser.new_context(
        viewport=dict(zip(("width", "height"), size)),
        service_workers="block",
        # WebKit's offline emulation blocks even local document navigation.
        # The route filter below blocks every network URL in a file test.
        offline=base.startswith("file:") and browser.browser_type.name != "webkit",
    )

    def route(request):
        # WebKit may expose its in-memory media blobs to request interception.
        blob = ("blob:null/", "blob:file:") if base.startswith("file:") else ("blob:" + base,)
        if request.request.url.startswith((base, *blob)):
            request.continue_()
        else:
            problems.append("Unexpected network request " + request.request.url[:128])
            request.abort()

    ctx.route("**/*", route)

    def inspect(page):
        page.on("pageerror", lambda exc: problems.append(str(exc)))
        page.on("console", lambda m: problems.append(m.text[:250]) if m.type == "error" else None)
        page.set_default_timeout(5000)

    ctx.on("page", inspect)
    try:
        yield ctx
        expect(not problems, problems[:6])
    finally:
        ctx.close()


LAYOUT = r"""() => {
  const failures = [];
  const room = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > room+2) failures.push('horizontal overflow');
  for (const el of document.querySelectorAll('[data-slide]:not([hidden]) .controls, .activity-bar, .heading, .entry-field, button.submit, .step')) {
    if (el.clientWidth && el.scrollWidth>el.clientWidth+2) failures.push(el.className+' overflow');
  }
  const one = document.querySelectorAll('article:not([hidden])');
  const stacked = document.querySelector('.layout[data-notes]');
  const expected = stacked ? stacked.querySelectorAll('[data-slide]').length : 1;
  if (one.length !== expected || document.querySelectorAll('#slides [aria-current]').length !== 1) failures.push('current slide');
  const node = document.getElementById(location.hash.slice(1))?.closest('[data-slide]') || one[0];
  const player = node.querySelector('.screen');
  if (player) {
    const r = player.getBoundingClientRect();
    if (Math.abs(r.width/r.height-4/3)>.01) failures.push('board aspect ratio');
    const bar = node.querySelector('.controls').getBoundingClientRect();
    if (bar.top < r.bottom-1) failures.push('controls on picture');
    const cap = node.querySelector('.caption span');
    const saves = cap.textContent;
    const data = JSON.parse(node.querySelector('[data-film]').dataset.film);
    for (const [, , subtitle] of data.captions) {
      cap.textContent = subtitle;
      const c = cap.getBoundingClientRect();
      if (c.top < r.top+.8*r.height-1 || c.bottom > r.bottom+1 || c.left<r.left-1 || c.right>r.right+1) {
        failures.push('caption clearance '+subtitle.length); break;
      }
    }
    cap.textContent = saves;
  }
  return failures;
}"""


# Compare semantic labels, after each action settles, in board coordinates.
GEOMETRY = r"""async () => {
  const slide = document.getElementById(location.hash.slice(1))?.closest('[data-slide]') ||
                document.querySelector('article:not([hidden])');
  const film = slide.querySelector('.film'), failures = new Set();
  const board = slide.querySelector('svg.board:not(.final)');
  if (!board) return {states:0, errors:[]};
  const data = film ? JSON.parse(film.dataset.film) : {events:[]};
  const tests = [...new Set([0,...data.events.map(e => e.t+e.ms)])].sort((a,b)=>a-b);
  const slider = film?.querySelector('.seek');
  await document.fonts.ready;
  for (const ms of tests) {
    if (slider) { slider.value = ms; slider.dispatchEvent(new Event('input')); }
    const r = board.getBoundingClientRect(), scale = r.width/960;
    const boxes = [];
    for (const el of board.querySelectorAll('text, math')) {
      const group = el.closest('[data-ink]');
      if (group && Number(group.getAttribute('opacity'))<.01) continue;
      const b = el.getBoundingClientRect();
      const name = group?.dataset.ink || el.textContent.trim().slice(0,24);
      const x=(b.x-r.x)/scale, y=(b.y-r.y)/scale;
      const w=b.width/scale, h=b.height/scale;
      if (x< -1 || y< -1 || x+w>961 || y+h> (film?576:590)) {
        failures.add(name+' outside ink area '+[x,y,x+w,y+h].map(Math.round));
      }
      for (const other of boxes) {
        const width = Math.min(x+w,other.x+other.w)-Math.max(x,other.x);
        const height = Math.min(y+h,other.y+other.h)-Math.max(y,other.y);
        if (width>3 && height>3) failures.add('overlap '+name+' / '+other.name);
      }
      boxes.push({name,x,y,w,h});
    }
  }
  if (slider) { slider.value=0; slider.dispatchEvent(new Event('input')); }
  return {states:tests.length, errors:[...failures]};
}"""


def check_fonts(page):
    page.wait_for_load_state("domcontentloaded")
    available = page.evaluate("""async () => {
      await document.fonts.load('16px Nunito');
      await document.fonts.ready;
      return [...document.fonts].every(f => f.status === 'loaded');
    }""")
    expect(available, "A packaged typeface did not load")


def sweep(browser, base, pages, sizes=SIZES):
    problems = []
    states = views = 0
    with session(browser, base) as ctx:
        page = ctx.new_page()
        for path in pages:
            page.goto(base + path)
            check_fonts(page)
            links = page.locator(".step").evaluate_all("nodes=>nodes.map(n=>n.hash)")
            for size in sizes:
                page.set_viewport_size(dict(zip(("width", "height"), size)))
                # ResizeObserver updates equation scrolling after the first frame's
                # animation callbacks. Measure the new layout on the next frame.
                page.evaluate(
                    "() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))"
                )
                for anchor in links:
                    page.locator('.step[href="' + anchor + '"]').evaluate("e=>e.click()")
                    reasons = page.evaluate(LAYOUT)
                    if size == sizes[0]:
                        result = page.evaluate(GEOMETRY)
                        states += result["states"]
                        reasons.extend(result["errors"])
                    if reasons:
                        problems.append((path + anchor, size, reasons))
                    views += 1
    return {"views": views, "states": states, "problems": problems}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("site", type=Path)
    p.add_argument("--http", action="store_true")
    p.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = p.parse_args()
    pages = [k for k in inventory(args.site)["files"] if k.startswith("pages/")]
    with sync_playwright() as driver:
        browser = getattr(driver, args.engine).launch(headless=True)
        try:
            if args.http:
                with serving(args.site) as base:
                    result = sweep(browser, base, pages)
            else:
                result = sweep(browser, args.site.resolve().as_uri() + "/", pages)
        finally:
            browser.close()
    print(json.dumps(result, ensure_ascii=False))
    return int(bool(result["problems"]))


if __name__ == "__main__":
    raise SystemExit(main())
