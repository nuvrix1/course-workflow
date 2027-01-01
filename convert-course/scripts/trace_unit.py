"""Trace local course pages or inspect unit openings from an outline."""

import argparse
import csv
import json
import re
from copy import deepcopy
from pathlib import Path
from urllib.parse import unquote, urlsplit

from cue_sheet import captions

try:
    from lxml import html
except ImportError:
    raise SystemExit("Install lxml to use the unit tracer.") from None


STAGES = ("lesson", "checkpoint", "practice")


def local_path(root, path, *, base=None):
    """Restrict links to files under the outline directory."""
    parsed = urlsplit(path)
    if (
        parsed.scheme or parsed.netloc or parsed.query or parsed.fragment
        or Path(unquote(parsed.path)).is_absolute() or not parsed.path
    ):
        raise ValueError("Expected a relative file path without a query or fragment")
    target = ((base or root) / unquote(parsed.path)).resolve()
    if not target.is_relative_to(root) or not target.is_file():
        raise ValueError("Missing file or reference outside the outline directory")
    return target


def catalog(manifest):
    entries = {}
    with manifest.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["unit", "title", "stage", "page", "print"]:
            raise ValueError("Expected unit,title,stage,page,print")
        for n, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Check the number of columns on row {n}")
            unit, title, stage, page, paper = (field.strip() for field in row.values())
            if not unit or not title or stage not in STAGES or not page:
                raise ValueError(f"Missing field or invalid stage on row {n}")
            entry = entries.setdefault(unit, {"title": title, "stages": {}})
            if title != entry["title"]:
                raise ValueError(f"Conflicting unit titles on row {n}")
            entry["stages"].setdefault(stage, []).append((page, paper))
    if not entries:
        raise ValueError("No units found")
    return entries


def read_page(path, *, opening=False):
    if path.suffix.lower() not in (".html", ".htm"):
        raise ValueError("Expected an HTML file")
    parser = html.HTMLParser(no_network=True)
    page = html.document_fromstring(path.read_text(encoding="utf-8-sig"), parser=parser)
    omit = "//template"
    if opening:
        # The standalone editions embed WebVTT beside their video elements.
        omit = "//template[not(@class='vtt') or *]|//*[@data-practice]"
    for node in page.xpath(
        f"//script|//style|{omit}|//*[@hidden]|//*[@aria-hidden='true']|"
        "//*[@data-submission]|//*[@data-feedback]|//*[@data-solution]"
    ):
        node.drop_tree()
    return page


def opening_catalog(manifest):
    """Read only the first prelecture link in each unit of an engineering outline."""
    if manifest.is_symlink():
        raise ValueError("Expected a regular course index")
    index = read_page(manifest)
    entries = {}
    for unit in index.xpath("//*[@id='catalog']//details[@id][nav/a[@data-to='prelecture']]"):
        key = unit.get("id")
        if "unit" in unit.classes:
            key = key.removeprefix("unit-")
        if not key or key in entries:
            raise ValueError("Missing or duplicate unit id in the course index")
        link = unit.xpath("(nav/a[@data-to='prelecture'])[1]")[0]
        path, _, fragment = link.get("href", "").partition("#")
        if not re.fullmatch(r"(?:[\w.-]+/)*[\w.-]+\.html?", path) or ".." in path.split("/"):
            raise ValueError("Expected a relative HTML page in the course index")
        heading = unit.find("summary")
        entries[key] = {
            "title": prose(heading) if heading is not None else key,
            "stages": {"lesson": [(path, "")]},
            "fragment": unquote(fragment),
        }
    if not entries:
        raise ValueError("No unit prelectures found under #catalog")
    return entries


def prose(node):
    """Skip form values and duplicate math."""
    node = deepcopy(node)
    for child in node.xpath(".//textarea|.//input|.//select|.//button|.//*[@contenteditable]"):
        child.drop_tree()
    for math in node.find_class("katex"):
        tex = math.xpath('.//annotation[@encoding="application/x-tex"]/text()')
        if tex:
            tail = math.tail
            math.clear()
            math.text, math.tail = f"${tex[0]}$", tail
    for child in node.xpath(".//annotation"):
        child.drop_tree()
    for child in node.xpath(".//sup|.//sub"):
        child.text = ("^{" if child.tag == "sup" else "_{") + (child.text or "")
        child.tail = "}" + (child.tail or "")
    for child in node.xpath(".//p|.//br|.//div"):
        child.tail = " " + (child.tail or "")
    return " ".join(node.text_content().split())


def targets(root, path, node, query):
    for value in node.xpath(query):
        file, _, fragment = value.partition("#")
        destination = urlsplit(file)
        if destination.scheme or destination.netloc:
            raise ValueError("Expected an in-course link")
        target = local_path(root, destination.path, base=path.parent) if destination.path else path
        yield target.relative_to(root).as_posix() + (f"#{fragment}" if fragment else "")


def parts(slide):
    for form in slide.xpath(".//*[@data-question]"):
        key = form.get("id")
        if not key:
            raise ValueError("Each question needs a stable id")
        fields = form.xpath(".//*[@data-kind]/@data-kind")
        if not fields:
            if "data-numeric" in form.attrib:
                fields = ["number"]
            elif "data-written" in form.attrib:
                fields = ["writing"]
            elif form.xpath('.//input[@type="checkbox"]'):
                fields = ["selection"]
            elif form.xpath('.//input[@type="radio"]'):
                fields = ["choice"]
            else:
                fields = ["inspect source"]
        yield key, fields, form


def describe(root, path, form):
    prompts = form.find_class("question-prompt")
    yield prose(prompts[0]) if prompts else "[inspect prompt]"
    labels = form.xpath('.//label[.//input[@type="radio" or @type="checkbox"]]')
    if labels:
        yield " | ".join(prose(label) or "[see figure]" for label in labels)
    for reason in form.find_class("reasoning"):
        yield "Optional writing: " + prose(reason)
    for group in form.find_class("review-links"):
        for link in targets(root, path, group, ".//a/@href"):
            yield "Review: " + link


def rehearsal_track(root, raw):
    # Silent courseflow builds still ship WebVTT for the board.
    film = json.loads(raw)
    base = film.get("base") if isinstance(film, dict) else None
    if isinstance(base, str) and re.fullmatch(r"[a-z0-9-]+--[a-z0-9-]+", base):
        return local_path(root, f"media/{base}.vtt")


def opening_text(root, path, clip):
    embedded = clip.xpath("following-sibling::*[1][self::template and @class='vtt']/text()")
    if embedded:
        return embedded[0]
    tracks = clip.xpath(".//track[not(@kind) or @kind='captions' or @kind='subtitles']/@src")
    track = None
    if tracks:
        track = local_path(root, tracks[0], base=path.parent)
    elif "data-film" in clip.attrib:
        track = rehearsal_track(root, clip.get("data-film"))
    if track is not None:
        if track.suffix.lower() != ".vtt":
            raise ValueError("Expected a WebVTT caption file")
        return track.read_text(encoding="utf-8-sig")


def opening_lines(root, path, clip, seconds):
    slides = clip.xpath("ancestor-or-self::*[@data-slide or @data-stage][1]")
    anchor = slides[0].get("id") if slides else None
    yield f"  {path.relative_to(root).as_posix()}" + (f"#{anchor}" if anchor else "")
    if slides:
        goals = slides[0].find_class("goal")
        if goals:
            yield f"    Goal: {prose(goals[0])}"
    text = opening_text(root, path, clip)
    shown = False
    if text:
        for start, end, words in captions(text):
            if start < seconds * 1000:
                shown = True
                yield f"    {start/1000:.3f}–{end/1000:.3f}  {words}"
    if not shown:
        yield "    No opening captions in this interval"


def opening_rows(root, pages, seconds, fragment=""):
    found = False
    for name, _ in pages:
        path = local_path(root, name)
        page = read_page(path, opening=True)
        if fragment and not page.xpath("//*[@id=$anchor]", anchor=fragment):
            raise ValueError(f"Missing prelecture anchor in {name}")
        for node in page.xpath(
            "//*[@data-film or self::video or self::audio or @data-question or "
            "self::form[@class='exercise']]"
            "[not(ancestor-or-self::*[@data-stage][@data-stage!='prelecture' and @data-stage!='lesson'])]"
            "[not($anchor) or ancestor-or-self::*[@id=$anchor] or preceding::*[@id=$anchor]]",
            anchor=fragment,
        ):
            question = "data-question" in node.attrib or node.tag == "form"
            if found and question:
                prompts = node.find_class("question-prompt") or node.xpath(".//legend")
                prompt = prose(prompts[0]) if prompts else ""
                anchor = f"#{node.get('id')}" if node.get("id") else ""
                yield f"  Next question: {name}{anchor}  {prompt}".rstrip()
                return
            if not found and not question:
                found = True
                yield from opening_lines(root, path, node, seconds)
    yield "  No following lesson question" if found else "  No assigned lesson clip"


def page_rows(root, path, paper, details):
    page = read_page(path)
    seen = set()
    for slide in page.xpath("//*[@data-slide]") or [page]:
        key = slide.get("id")
        name = path.relative_to(root).as_posix() + (f"#{key}" if key else "")
        headings = slide.xpath(".//h1|.//h2")
        title = prose(headings[0]) if headings else ""
        label = "Optional " if "data-practice" in slide.attrib else ""
        yield f"  {label}{name}  {title}".rstrip()
        if details:
            tracks = list(targets(root, path, slide, ".//track/@src"))
            if not tracks:
                for raw in slide.xpath(".//@data-film"):
                    track = rehearsal_track(root, raw)
                    if track is not None:
                        tracks.append(track.relative_to(root).as_posix())
            for track in tracks:
                yield "    Captions: " + track
            for stem in slide.find_class("problem-base-question"):
                yield "    " + prose(stem)
        for question, fields, form in parts(slide):
            if question in seen:
                raise ValueError(f"Duplicate question id in {name}")
            seen.add(question)
            yield f'    {question} [{" + ".join(fields)}]'
            if details:
                for line in describe(root, path, form):
                    yield "      " + line
    if paper:
        printed = read_page(local_path(root, paper))
        ids = set(printed.xpath("//*[@data-question]/@id"))
        yield f"  Print match: {len(seen & ids)} of {len(seen)}"
        if ids - seen:
            yield "    Print only: " + ", ".join(sorted(ids - seen))
        if seen - ids:
            yield "    Page only: " + ", ".join(sorted(seen - ids))


def trace(manifest, unit=None, *, details=False, openings=None):
    root = manifest.resolve().parent
    if manifest.suffix.lower() in (".htm", ".html"):
        if openings is None:
            raise ValueError("Use --openings SECONDS with a course index")
        entries = opening_catalog(manifest)
    else:
        entries = catalog(manifest)
    if unit is not None and unit not in entries:
        raise ValueError("Unknown unit")
    if openings is not None:
        selected = entries if unit is None else {unit: entries[unit]}
        for key, entry in selected.items():
            yield f'{key}  {entry["title"]}'
            yield from opening_rows(
                root, entry["stages"].get("lesson", []), openings, entry.get("fragment", "")
            )
        return
    if unit is None:
        for key, entry in entries.items():
            yield f'{key}  {entry["title"]}  ({len(entry["stages"])}/{len(STAGES)} stages)'
        return
    selected = entries[unit]
    yield f'{unit}  {selected["title"]}'
    for stage in STAGES:
        pages = selected["stages"].get(stage, [])
        yield stage if pages else f"{stage} (no pages listed)"
        for page, paper in pages:
            yield from page_rows(root, local_path(root, page), paper, details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="CSV outline or local engineering index for --openings")
    parser.add_argument("unit", nargs="?", help="Omit to list units")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--details", action="store_true",
                      help="Include prompts, choices, caption paths and review links")
    mode.add_argument("--openings", type=int, metavar="SECONDS",
                      help="Show the first assigned clip's opening captions and next lesson question")
    args = parser.parse_args()
    if args.details and args.unit is None:
        parser.error("Choose a unit to trace")
    if args.openings is not None and args.openings < 1:
        parser.error("Choose a positive number of seconds")
    try:
        print("\n".join(trace(args.manifest, args.unit, details=args.details, openings=args.openings)))
    except (OSError, ValueError, csv.Error, html.etree.ParserError) as exc:
        parser.error(f"Check the outline and pages ({exc})")


if __name__ == "__main__":
    main()
