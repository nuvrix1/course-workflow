"""Trace a unit from a local CSV outline and static HTML pages."""

import argparse
import csv
import json
import re
from copy import deepcopy
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    from lxml import html
except ImportError:
    raise SystemExit("Install lxml to use the unit tracer.") from None


STAGES = ("lesson", "checkpoint", "practice")


def local_path(root, path, *, base=None):
    """Resolve a relative reference to a local file inside the outline directory."""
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


def read_page(path):
    if path.suffix.lower() not in (".html", ".htm"):
        raise ValueError("Expected an HTML file")
    parser = html.HTMLParser(no_network=True)
    page = html.document_fromstring(path.read_text(encoding="utf-8-sig"), parser=parser)
    for node in page.xpath(
        "//script|//style|//template|//*[@hidden]|//*[@aria-hidden='true']|"
        "//*[@data-submission]|//*[@data-feedback]|//*[@data-solution]"
    ):
        node.drop_tree()
    return page


def prose(node):
    """Extract the teaching text without saved form values or duplicate math."""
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
                # Rehearsals have timed captions without an audio player.
                for raw in slide.xpath(".//@data-film"):
                    film = json.loads(raw)
                    base = film.get("base") if isinstance(film, dict) else None
                    if isinstance(base, str) and re.fullmatch(r"[a-z0-9-]+--[a-z0-9-]+", base):
                        track = local_path(root, f"media/{base}.vtt")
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


def trace(manifest, unit=None, *, details=False):
    root = manifest.resolve().parent
    entries = catalog(manifest)
    if unit is None:
        for key, entry in entries.items():
            yield f'{key}  {entry["title"]}  ({len(entry["stages"])}/{len(STAGES)} stages)'
        return
    if unit not in entries:
        raise ValueError("Unknown unit")
    selected = entries[unit]
    yield f'{unit}  {selected["title"]}'
    for stage in STAGES:
        pages = selected["stages"].get(stage, [])
        yield stage if pages else f"{stage} (no pages listed)"
        for page, paper in pages:
            yield from page_rows(root, local_path(root, page), paper, details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Path to the CSV outline")
    parser.add_argument("unit", nargs="?", help="Omit to list units")
    parser.add_argument("--details", action="store_true",
                        help="Include prompts, choices, caption paths and review links")
    args = parser.parse_args()
    if args.details and args.unit is None:
        parser.error("Choose a unit to trace")
    try:
        print("\n".join(trace(args.manifest, args.unit, details=args.details)))
    except (OSError, ValueError, csv.Error, html.etree.ParserError) as exc:
        parser.error(f"Check the outline and pages ({exc})")


if __name__ == "__main__":
    main()
