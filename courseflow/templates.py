"""Expand concise teaching records into the ordinary slide and response schema."""

import csv
import json
import textwrap
from itertools import groupby

from .author import event, field, film, formula, part, problem, scene, text
from .common import Problem, invalid, pairs, plain, require, slug


def board_lesson(slide):
    """Plan stable rows from the full derivation before the first reveal."""
    if not isinstance(slide, dict) or slide.get("kind") != "board":
        return slide
    extras = set(slide) - {"id", "title", "kind", "alt", "cues", "aliases", "optional"}
    require(not extras, f"Unknown board fields {sorted(extras)}")
    script = slide.get("cues")
    require(isinstance(script, list) and script, "A board lesson needs spoken cues")
    require("id" in slide and "title" in slide, "Give the board an id and title")
    art, cues, used, current = {}, [], [], []
    for original in script:
        require(isinstance(original, dict), "Expected board cue objects")
        cue = original.copy()
        require("events" not in cue, "Use a film for custom events")
        slug(cue.get("id"))
        require("say" in cue, "Each board cue needs speech")
        cue.setdefault("label", cue["id"].replace("-", " ").capitalize())
        if "write" in cue or "formula" in cue:
            math = "formula" in cue
            require(not ("write" in cue and math), "Choose a line of text or a formula")
            ink = plain(cue.pop("formula" if math else "write"))
            pieces = (
                [ink]
                if math
                else textwrap.wrap(ink, 36, break_long_words=False, break_on_hyphens=False)
            )
            require(
                len(pieces) <= 2 and max(map(len, pieces)) <= 110,
                "Split a long board into two cues",
            )
            keep = cue.pop("keep", 0)
            require(
                type(keep) is int and 0 <= keep <= min(2, len(current)),
                "Cannot keep that many earlier lines",
            )
            staying = current[-keep:] if keep else []
            leaving = current[:-keep] if keep else current[:]
            number = max((row[0] for row in staying), default=-1) + 1
            # Reserve final positions. When the top row scrolls off, advance
            # retained work together before revealing the next expression.
            shift = max(0, number - 2)
            if shift:
                number -= shift
            lines = []
            for i, piece in enumerate(pieces):
                name = f"row-{cue['id']}-{i + 1}"
                place = 125 + 155 * number + (i - (len(pieces) - 1) / 2) * 48
                art[name] = formula(480, place, piece, 41) if math else text(480, place, piece, 35)
                lines.append(name)
            trigger = cue.pop("at", 0)
            answer = cue.pop("answer", False)
            cue["events"] = []
            moves = {}
            current = []
            for old, names in staying:
                for name in names:
                    if shift:
                        moves[name] = [
                            0,
                            125
                            + 155 * (old - shift)
                            - art[name]["at"][1]
                            + (names.index(name) - (len(names) - 1) / 2) * 48,
                        ]
                current.append((old - shift, names))
            if leaving or moves:
                cue["events"].append(
                    event(
                        0,
                        hide=" ".join(k for _, xs in leaving for k in xs),
                        move=moves,
                        ms=800 if moves else 280,
                    )
                )
            current.append((number, lines))
            if moves and trigger == 0:
                raise Problem("Give the next line a later spoken trigger so earlier work can move")
            cue["events"].append(event(trigger, " ".join(lines), answer=answer))
            used.extend(lines)
        cues.append(cue)
    require(used, "Add write or formula to at least one cue")
    return film(
        slide["id"],
        slide["title"],
        scene(plain(slide.get("alt")), art),
        *cues,
        **{k: slide[k] for k in ("optional", "aliases") if k in slide},
    )


COLUMNS = (
    "slide",
    "title",
    "stem",
    "part",
    "prompt",
    "field",
    "label",
    "type",
    "answer",
    "unit",
    "choices",
    "feedback",
    "hint",
    "solution",
    "rubric",
)


STORY_COLUMNS = (
    "slide",
    "title",
    "alt",
    "cue",
    "label",
    "say",
    "write",
    "formula",
    "at",
    "keep",
    "predict",
    "answer",
    "hold",
    "speed",
)


def table_rows(path, columns):
    try:
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = csv.DictReader(f, strict=True)
            require(
                tuple(rows.fieldnames or []) == columns, f"Expected the header {','.join(columns)}"
            )
            records = list(rows)
    except csv.Error as error:
        raise Problem(f"Check the CSV near line {rows.line_num} ({error})") from error
    require(
        records and all(None not in row and None not in row.values() for row in records),
        "Check for empty input or misaligned columns",
    )
    return records


def cell(text):
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def storyboard(path):
    """Expand each run of narrated ideas into one auto-arranged board."""
    slides = []
    for sid, group in groupby(table_rows(path, STORY_COLUMNS), key=lambda r: r["slide"]):
        rows = list(group)
        first = rows[0]
        cues = []
        for row in rows:
            require(
                all(row[k] in ("", first[k]) for k in ("title", "alt")),
                f"Conflicting titles or descriptions in {sid}",
            )
            cue = {"id": row["cue"], "say": row["say"]}
            for name in ("label", "write", "formula", "at"):
                if row[name]:
                    cue[name] = row[name]
            for name in ("predict", "answer"):
                if row[name]:
                    require(
                        row[name].lower() in ("true", "false", "yes", "no"),
                        f"Use yes or no for {name} in {sid}/{cue['id']}",
                    )
                    cue[name] = row[name].lower() in ("true", "yes")
            for name in ("keep", "speed", "hold"):
                if row[name]:
                    cue[name] = int(row[name]) if name == "keep" else float(row[name])
            cues.append(cue)
        slides.append(
            {"kind": "board", "id": sid, "title": first["title"], "alt": first["alt"], "cues": cues}
        )
    return slides


def import_table(path):
    """Rows are independent fields. Consecutive identical group IDs form one submission."""
    from .catalog import check_part, check_title

    records = table_rows(path, COLUMNS)
    slides, groups, seen = [], set(), set()
    for sid, section in groupby(records, key=lambda r: r["slide"]):
        slug(sid)
        require(sid not in seen, f"Keep rows for {sid} together")
        seen.add(sid)
        ordered = list(section)
        title, stem = ordered[0]["title"], ordered[0]["stem"]
        check_title(title)
        require(
            all((r["title"], r["stem"]) == (title, stem) for r in ordered),
            f"Use consistent titles and givens in {sid}",
        )
        parts = []
        for pid, group in groupby(ordered, key=lambda r: r["part"]):
            entries = list(group)
            first = entries[0]
            fields = []
            for row in entries:
                require(
                    all(row[k] == first[k] for k in ("prompt", "solution", "hint")),
                    f"Check the shared prompt and solution for {pid}",
                )
                props = {k: row[k] for k in ("unit", "feedback", "rubric") if row[k]}
                if row["choices"]:
                    props["choices"] = cell(row["choices"])
                kind = row["type"]
                value = row["answer"] or None
                if value and kind in ("number", "complex", "multi", "short"):
                    value = cell(value)
                fields.append(field(row["field"], kind, row["label"], value, **props))
            obj = part(
                pid,
                first["prompt"],
                fields,
                first["solution"],
                **({"hint": first["hint"]} if first["hint"] else {}),
            )
            check_part(obj, groups, [], {})
            parts.append(obj)
        slides.append(problem(sid, title, *parts, **({"body": [stem]} if stem else {})))
    return slides
