"""Integration checks on the shipped fictional course. Only isolated test contexts."""

import argparse
import json
from pathlib import Path

from browser_check import check_fonts, expect, serving, session, until
from playwright.sync_api import expect as pw
from playwright.sync_api import sync_playwright


def visit(page, base, relative):
    if page.url.startswith(base):
        check_fonts(page)
    page.goto(base + relative)
    check_fonts(page)


def seek(player, ms):
    player.locator(".seek").evaluate(
        "(e,ms)=>{e.value=ms; e.dispatchEvent(new Event('input'));}", ms
    )


def ms(player):
    return int(player.locator(".seek").input_value())


def motion(page, base, voiced):
    visit(page, base, "pages/flow.html#slide-start")
    current = page.locator("#slide-basin")
    pw(current).to_be_visible()
    player = current.locator(".player")
    data = json.loads(current.locator(".film").get_attribute("data-film"))
    expect(not player.locator(".start").is_hidden(), "must wait for play")
    expect(player.locator("audio").count() == int(voiced), "expected media mode")
    if voiced:
        expect(player.locator("audio").evaluate("x=>x.paused"), "autoplay")
    expected = [1.25, 1.5, 1.75, 2, 0.5, 0.75, 1]
    for r in expected:
        player.locator(".speed").click()
        pw(player.locator(".speed")).to_have_text(f"{r:g}×")
    player.locator(".cc").click()
    two_lines = next((a, text) for a, b, text in data["captions"] if "\n" in text)
    seek(player, two_lines[0] + 40)
    pw(player.locator(".caption")).to_have_text("")
    player.locator(".cc").click()
    pw(player.locator(".caption")).to_have_text(two_lines[1])
    answer = next(e for e in data["events"] if e["id"] == "eight")
    ink = player.locator('[data-ink="eight"]')
    for offset, opacity in ((-100, 0), (200, 0.5), (600, 1), (-100, 0)):
        seek(player, answer["t"] + offset)
        until(
            lambda expected=opacity: abs(float(ink.get_attribute("opacity")) - expected) < 0.04,
            "seek reveal",
        )
    hold = next(c for c in data["cues"] if c["predict"])
    seek(player, hold["end"] - 1700)
    pw(ink).to_have_attribute("opacity", "0")
    question = next(text for _, end, text in data["captions"] if end == hold["end"])
    pw(player.locator(".caption")).to_have_text(question)
    current.locator(".pause-idea").check()
    seek(player, hold["end"] - 390)
    player.locator(".play").click()
    until(
        lambda: (
            player.locator(".play").get_attribute("aria-label") == "Play"
            and abs(ms(player) - hold["end"]) < 20
        ),
        "idea stop",
    )
    expect(ms(player) <= hold["end"], "paused after giving away answer")
    pw(player.locator(".caption")).to_have_text(question)
    pw(ink).to_have_attribute("opacity", "0")
    current.locator(".pause-idea").uncheck()
    current.locator(".transcript summary").click()
    current.locator('[data-cue="valves"]').click()
    expected_ms = data["cues"][1]["t"]
    until(lambda: abs(ms(player) - expected_ms) < 15, "paused transcript seek")
    pw(player.locator(".play")).to_have_attribute("aria-label", "Play")
    player.locator(".play").click()
    until(lambda: ms(player) > expected_ms + 150, "advance")
    current.locator('[data-cue="watch"]').click()
    until(lambda: 100 < ms(player) < expected_ms, "playing transcript seek")
    pw(player.locator(".play")).to_have_attribute("aria-label", "Pause")
    player.locator(".speed").click()
    player.locator(".cc").click()
    page.locator('.step[href="#slide-gap"]').click()
    if voiced:
        expect(player.locator("audio").evaluate("x=>x.paused"), "two audible clips")
    gap = page.locator("#slide-gap")
    pw(gap.locator(".speed")).to_have_text("1.25×")
    pw(gap.locator(".cc")).to_have_attribute("aria-pressed", "false")
    info = json.loads(gap.locator(".film").get_attribute("data-film"))
    slide_move = next(item for item in info["events"] if item["op"] == "move")
    seek(gap, slide_move["t"] + 575)
    moving = gap.locator('[data-ink="start"]')
    until(lambda: "-112" in moving.get_attribute("transform"), "mid equation motion")
    seek(gap, slide_move["t"] - 50)
    until(lambda: moving.get_attribute("transform") == "translate(0 0)", "reverse equation motion")
    for where in ("#slide-rate", "#slide-slope", "#slide-direction"):
        page.locator('.step[href="' + where + '"]').click()
        pw(page.locator("article:visible")).to_have_count(1)
        pw(page.locator('#slides [aria-current="step"]')).to_have_attribute("href", where)
    page.go_back()
    pw(page.locator("#slide-slope")).to_be_visible()
    page.go_forward()
    pw(page.locator("#slide-direction")).to_be_visible()
    visit(page, base, "pages/gauges.html#slide-worked")
    pw(page.locator("#slide-worked .speed")).to_have_text("1.25×")
    pw(page.locator("#slide-worked .cc")).to_have_attribute("aria-pressed", "false")
    page.locator("#slide-worked .cc").click()
    visit(page, base, "pages/flow.html?at=3.5#slide-slope")
    until(lambda: abs(ms(page.locator("#slide-slope")) - 3500) < 10, "time link")
    page.locator("#slide-slope .speed").click()
    visit(page, base, "index.html")
    pw(page.locator("[data-continue]")).to_have_count(0)
    page.locator('#unit-flow a[href="pages/flow.html"]').click()
    pw(page.locator("#slide-basin")).to_be_visible()


def exercises(page, ctx, base):
    visit(page, base, "pages/gauges.html")
    form = page.locator("#part-fill")
    pw(form).to_be_visible()
    fields = form.locator("input")
    form.locator(".submit").click()
    pw(form.locator("[role=tab]")).to_have_count(0)
    fields.nth(0).fill("9/3")
    fields.nth(1).fill("10")
    form.locator(".submit").click()
    expect(
        form.locator("fieldset").evaluate_all("nodes=>nodes.map(n=>n.dataset.result)")
        == ["correct", "wrong", "blank"],
        "grading mixed attempt",
    )
    pw(form.locator(".solution")).to_be_hidden()
    pw(form.locator(".submitted")).to_have_count(2)
    form.locator(".hint summary").click()
    form.locator(".review-links a").last.click()
    pw(page.locator("#slide-worked")).to_be_visible()
    check_fonts(page)
    page.locator(".back").click()
    pw(fields.nth(0)).to_have_value("9/3")
    pw(fields.nth(1)).to_have_value("10")
    fields.nth(1).fill("15")
    fields.nth(2).fill("sqrt(25)")
    pw(form.locator('[data-field="gap"] .verdict')).to_have_text("")
    pw(form.locator('[data-field="rate"] .verdict')).to_have_text("Correct")
    form.locator(".submit").click()
    pw(form.locator(".solution")).to_be_visible()
    tabs = form.locator("[role=tab]")
    pw(tabs).to_have_count(2)
    tabs.first.press("ArrowRight")
    pw(tabs.last).to_have_attribute("aria-selected", "true")
    pw(form.locator("[role=tabpanel]")).to_contain_text("10")
    pw(fields.nth(1)).to_have_value("15")
    pw(form).to_have_attribute("data-grade", "correct")
    page.reload()
    check_fonts(page)
    pw(form).to_have_attribute("data-grade", "correct")
    fields.nth(2).fill("77")
    pw(form.locator(".solution")).to_be_hidden()
    pw(tabs).to_have_count(2)
    visit(page, base, "pages/gauges.html#part-sketch")
    pad = page.locator("#part-sketch canvas").first
    rect = pad.bounding_box()
    if not rect or rect["y"] < 0:
        pad.scroll_into_view_if_needed()
        rect = pad.bounding_box()
    for delta in (42, 100):
        page.mouse.move(rect["x"] + 10, rect["y"] + 20)
        page.mouse.down()
        page.mouse.move(rect["x"] + 180, rect["y"] + delta, steps=6)
        page.mouse.up()
    page.locator("#part-sketch [data-undo]").click()
    page.locator("#part-sketch textarea").fill("Rise, then descend.")
    page.reload()
    check_fonts(page)
    pw(page.locator("#part-sketch [data-undo]")).to_be_enabled()
    page.locator("#part-sketch .submit").click()
    pw(page.locator("#part-sketch .verdict")).to_have_text("Self-check")
    pw(page.locator("#part-sketch .solution")).to_be_hidden()
    pw(page.locator("#part-sketch [role=tabpanel] canvas")).to_have_count(1)
    page.locator("#part-sketch .reveal").click()
    pw(page.locator("#part-sketch .solution")).to_be_visible()
    other = ctx.new_page()
    visit(other, base, "pages/gauges.html#part-inverse")
    other.locator("#part-inverse input").fill("15/4")
    page.bring_to_front()
    page.locator("#part-sketch textarea").click()
    page.locator("#part-sketch textarea").fill("Rise for four minutes, then descend.")
    pw(page.locator("#part-sketch textarea")).to_have_value("Rise for four minutes, then descend.")
    page.reload()
    check_fonts(page)
    other.reload()
    check_fonts(other)
    pw(page.locator("#part-inverse input")).to_have_value("15/4")
    pw(other.locator("#part-sketch textarea")).to_have_value("Rise for four minutes, then descend.")
    check_fonts(other)
    other.close()
    visit(page, base, "pages/flow-check.html")
    check = page.locator("#part-both")
    check.locator('input[value="earlier"]').check()
    check.locator(".submit").click()
    pw(check.locator(".diagnostic")).to_contain_text("Compare")
    check.locator(".reveal").click()
    check.locator(".note summary").click()
    check.locator(".note textarea").fill("What stays in the tank?")
    pw(check.locator(".solution")).to_be_visible()
    pw(check).to_have_attribute("data-grade", "wrong")
    check.locator('input[value="same"]').check()
    pw(check.locator(".solution")).to_be_hidden()
    pw(check).to_have_attribute("data-grade", "")
    check.locator(".submit").click()
    pw(check).to_have_attribute("data-grade", "correct")
    check.locator(".hint summary").click()
    check.locator(".review-links a").first.click()
    pw(page.locator("#slide-rate")).to_be_visible()
    check_fonts(page)
    expect(ms(page.locator("#slide-rate")) > 0, "review cue must have time")
    page.locator(".back").click()
    pw(check.locator(".note textarea")).to_have_value("What stays in the tank?")
    pw(check.locator("[role=tab]")).to_have_count(2)
    visit(page, base, "pages/gauges.html#slide-steps")
    pw(page.locator("#part-drain")).to_be_hidden()
    page.locator("#part-gain input").fill("4")
    page.locator("#part-gain .submit").click()
    pw(page.locator("#part-drain")).to_be_visible()
    visit(page, base, "pages/gauges.html#slide-measure")
    page.locator("#slide-measure .lesson-nav a").last.click()
    pw(page.locator("#slide-turn")).to_be_visible()
    visit(page, base, "print/gauges.html")
    pw(page.locator("form,.solution,.submitted,[data-fields]")).to_have_count(0)


def navigation(page, ctx, base):
    visit(page, base, "index.html")
    pw(page.locator(".section[open]")).to_have_count(1)
    pw(page.locator(".unit[open]")).to_have_count(1)
    page.locator("#unit-valves > summary").click()
    page.locator("[data-expand]").click()
    pw(page.locator(".unit[open]")).to_have_count(2)
    page.locator("#section-water > summary").click()
    pw(page.locator(".unit[open]")).to_have_count(0)
    page.locator("[data-collapse]").click()
    pw(page.locator(".section[open]")).to_have_count(0)
    visit(page, base, "pages/flow.html#slide-explore")
    slider = page.locator('[name="drain"]')
    slider.focus()
    slider.press("ArrowRight")
    pw(page.locator("[data-reading]")).to_have_text("1.5 L/min")
    expect("NaN" not in page.locator(".curves path").first.get_attribute("d"), "invalid graph")
    page.locator(".lab-data summary").click()
    pw(page.locator(".lab-data tr")).to_have_count(12)
    page.set_viewport_size({"width": 320, "height": 568})
    page.locator("[data-menu]").click()
    pw(page.locator("#slides .active")).to_be_in_viewport()
    page.locator('.step[href="#slide-recap"]').click()
    pw(page.locator("#slides")).to_be_hidden()
    page.locator("[data-menu]").click()
    pw(page.locator("#slides .active")).to_be_in_viewport()
    page.keyboard.press("Escape")
    pw(page.locator("#slides")).to_be_hidden()
    page.locator(".unit-title").click()
    pw(page.locator("#unit-flow > .entries")).to_be_visible()
    page.set_viewport_size({"width": 1200, "height": 900})
    other = ctx.new_page()
    visit(other, base, "pages/flow-notes.html")
    page.keyboard.press("Control+=")
    until(lambda: other.locator("body").evaluate("e=>e.style.zoom") == "1.1", "zoom across tabs")
    page.keyboard.press("Control+0")
    until(lambda: other.locator("body").evaluate("e=>e.style.zoom") == "1", "zoom reset")
    other.locator(".enlarge").click()
    pw(other.locator("dialog")).to_be_visible()
    other.keyboard.press("Escape")
    pw(other.locator("dialog")).to_be_hidden()
    check_fonts(other)
    other.close()


def capstone(page, ctx, base):
    visit(page, base, "pages/calibration.html#slide-bench")
    rate = page.locator('[name="rate"]')
    readings = page.locator("[data-reading]")
    pw(readings).to_have_text(["12 L", "16 L", "5 min"])
    rate.evaluate("(e)=>{e.value=2.5;e.dispatchEvent(new Event('input',{bubbles:true}))}")
    pw(readings).to_have_text(["14 L", "19 L", "4 min"])
    rate.press("ArrowLeft")
    pw(readings.first).to_have_text("13.96 L")
    visit(page, base, "pages/dispatch.html#part-interval")
    form = page.locator("#part-interval")
    form.locator("input").first.fill("9/7")
    form.locator("select").first.select_option("open")
    form.locator("input").last.fill("2.25")
    form.locator("select").last.select_option("open")
    form.locator(".submit").click()
    pw(form).to_have_attribute("data-grade", "wrong")
    pw(form.locator(".submitted")).to_have_count(4)
    pw(form.locator(".solution")).to_be_hidden()
    form.locator("select").first.select_option("closed")
    form.locator(".submit").click()
    pw(form).to_have_attribute("data-grade", "correct")
    pw(form.locator(".solution")).to_be_visible()
    page.locator("#part-launch input").fill("15*7/9")
    page.locator("#part-launch .submit").click()
    pw(page.locator("#part-launch")).to_have_attribute("data-grade", "correct")
    page.locator("#part-discrete input").fill("12")
    page.locator("#part-discrete .submit").click()
    pw(page.locator("#part-discrete")).to_have_attribute("data-grade", "correct")
    visit(page, base, "pages/dispatch.html#part-test")
    page.locator("#part-test input").fill("18/11")
    page.locator("#part-test .submit").click()
    pw(page.locator("#part-test")).to_have_attribute("data-grade", "correct")
    visit(page, base, "print/calibration.html")
    page.emulate_media(media="print")
    pw(page.locator(".paper-passage")).to_have_count(46)
    expect(page.locator(".paper-passage svg").first.is_visible(), "printed derivation")
    pw(page.locator(".history,.previous,.solution,form")).to_have_count(0)


def restricted(page, ctx, base):
    page.add_init_script("""Object.defineProperty(window,'localStorage',{
        get(){throw new DOMException('Storage disabled','SecurityError');}});""")
    page.emulate_media(reduced_motion="reduce")
    visit(page, base, "pages/flow.html#slide-basin")
    pw(page.locator("#storage-error")).to_be_visible()
    player = page.locator("#slide-basin .player")
    data = json.loads(page.locator("#slide-basin .film").get_attribute("data-film"))
    answer = next(e for e in data["events"] if e["id"] == "eight")
    seek(player, answer["t"] + 5)
    pw(player.locator('[data-ink="eight"]')).to_have_attribute("opacity", "1")
    player.locator(".speed").click()
    pw(player.locator(".speed")).to_have_text("1.25×")
    player.locator(".cc").click()
    pw(player.locator(".cc")).to_have_attribute("aria-pressed", "false")
    page.locator('.step[href="#slide-gap"]').click()
    pw(page.locator("#slide-gap .speed")).to_have_text("1.25×")
    visit(page, base, "pages/gauges.html#part-fill")
    form = page.locator("#part-fill")
    form.locator("input").first.fill("3")
    form.locator(".submit").click()
    pw(form.locator("fieldset").first).to_have_attribute("data-result", "correct")
    pw(form.locator("[role=tab]")).to_have_count(1)


def returning(page, ctx, base):
    visit(page, base, "pages/gauges.html#part-fill")
    form = page.locator("#part-fill")
    form.locator("input").first.fill("4")
    form.locator(".submit").click()
    form.locator(".hint summary").click()
    form.locator(".review-links a").last.click()
    pw(page.locator("#slide-worked")).to_be_visible()
    check_fonts(page)
    page.reload()
    pw(page.locator(".back")).to_have_attribute("href", "gauges.html#part-fill")
    visit(page, base, "pages/flow-notes.html")
    visit(page, base, "index.html")
    pw(page.locator("[data-continue]")).to_have_count(0)
    page.locator('#unit-flow a[href="pages/gauges.html"]').click()
    pw(form.locator("input").first).to_have_value("4")
    # Recreate the storage boundary of a change from a written to a numeric response.
    form.evaluate("""node=>{
     const start=Course.prefix+Course.part+node.id+':';
     localStorage.removeItem(start+node.dataset.version);
     localStorage.setItem(start+'former',JSON.stringify({
        answers:{old:'Proposed calculation for the first edition'},note:'Earlier explanation',
        attempts:[{answers:{old:'Previous'},results:[{state:'correct'}]}]}));
    }""")
    check_fonts(page)
    page.reload()
    pw(form.locator("input").first).to_have_value("")
    pw(form.locator(".previous")).to_be_visible()
    form.locator(".previous summary").click()
    pw(form.locator(".previous")).to_contain_text("Earlier explanation")
    pw(form.locator("[role=tab]")).to_have_count(0)
    pw(form.locator(".solution")).to_be_hidden()
    form.locator("input").first.fill("3")
    form.locator(".submit").click()
    pw(form.locator("[role=tab]")).to_have_count(1)
    page.reload()
    pw(form.locator("input").first).to_have_value("3")
    pw(form.locator(".previous")).to_contain_text("Earlier explanation")
    pw(form.locator("[role=tab]")).to_have_count(1)


def walk(browser, base, voiced):
    for group in (motion, exercises, navigation, capstone, restricted, returning):
        with session(browser, base) as ctx:
            page = ctx.new_page()
            if group == motion:
                group(page, base, voiced)
            else:
                group(page, ctx, base)
            check_fonts(page)
        print(base.split(":")[0], group.__name__, "passed", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("site", type=Path)
    p.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    p.add_argument("--transport", choices=("http", "file", "both"), default="both")
    p.add_argument("--silent", action="store_true")
    args = p.parse_args()
    with sync_playwright() as driver:
        browser = getattr(driver, args.engine).launch(headless=True)
        try:
            if args.transport != "file":
                with serving(args.site) as base:
                    walk(browser, base, not args.silent)
            if args.transport != "http":
                walk(browser, args.site.resolve().as_uri() + "/", not args.silent)
        finally:
            browser.close()
