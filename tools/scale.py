"""Repeatable synthetic load test. Never uses teaching sources or speech models."""

import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from courseflow.author import activity, field, part, problem
from courseflow.build import compile_course
from courseflow.checks import inventory
from courseflow.common import load, write_json


def synthesize(root, units, questions):
    sections = []
    for i in range(1, units + 1):
        key = f"batch-{i}"
        if (i - 1) % 10 == 0:
            sections.append(
                {"id": "set-" + key, "title": f"Batch collection {len(sections) + 1}", "units": []}
            )
        unit = {
            "id": key,
            "title": f"Packing batch {i}",
            "goal": "Check the final number of pieces.",
            "prelecture": "lesson-" + key,
            "checkpoint": "check-" + key,
            "homework": "practice-" + key,
        }
        if i > 1:
            unit["requires"] = [f"batch-{i - 1}"]
        sections[-1]["units"].append(unit)

        def challenge(j, batch=i):
            n = (batch + 3 * j) % 21 + 3
            return problem(
                "case-" + str(j),
                f"Order of {n} trays, case {j}",
                part(
                    f"response-{j}",
                    "How many pieces and how many trays?",
                    [
                        field("count", "number", "Pieces", n * 5),
                        field("trays", "number", "Trays", n),
                    ],
                    f"{n} multiplied by five gives {n * 5} pieces.",
                    hint="Count each row once.",
                ),
                body=[f"Pack {n} trays of five pieces."],
            )

        lesson = {
            "kind": "board",
            "id": "compare",
            "title": "Counting a pair of trays",
            "alt": "Rows of five pieces on two trays.",
            "cues": [
                {
                    "id": "first",
                    "label": "One tray",
                    "say": "A tray holds five pieces.",
                    "write": "One tray",
                    "at": "tray",
                },
                {
                    "id": "think",
                    "label": "Two trays",
                    "say": "A second tray arrives. How many pieces are there now?",
                    "write": "Two trays",
                    "keep": 1,
                    "predict": True,
                },
                {
                    "id": "count",
                    "label": "The count",
                    "say": "Five on each tray gives ten pieces in all.",
                    "formula": "2 \\times 5 = 10",
                    "at": "ten",
                    "answer": True,
                    "keep": 1,
                },
            ],
        }
        activity(root, unit["prelecture"], "Review the trays", lesson, challenge(1))
        activity(root, unit["checkpoint"], "A second order", challenge(2))
        activity(
            root,
            unit["homework"],
            "Independent orders",
            *(challenge(j) for j in range(3, questions + 3)),
            solve=questions * 2,
        )
    write_json(
        root / "course.json",
        {
            "id": "stress",
            "edition": "one",
            "schema": 1,
            "title": "Packing orders",
            "sections": sections,
        },
    )


def run(root, units, questions, compare):
    source, dest = root / "source", root / "site"
    synthesize(source, units, questions)

    def build(site):
        start, cpu = perf_counter(), process_time()
        report = compile_course(source, site, strict=True)
        return {
            "wall_seconds": round(perf_counter() - start, 3),
            "cpu_seconds": round(process_time() - cpu, 3),
            **report["totals"],
        }

    cold = build(dest)
    hot = build(dest)
    key = source / f"activities/practice-batch-{max(1, units // 2)}.json"
    content = load(key)
    content["slides"][0]["parts"][0]["hint"] = "Make equal rows, then multiply."
    write_json(key, content)
    edit = build(dest)
    expected = {"activities": units * 3, "fields": units * (questions + 2) * 2, "films": units}
    for prop, count in expected.items():
        if cold[prop] != count:
            raise RuntimeError(f"Unexpected {prop}")
    if (
        hot["activities_built"]
        or hot["files_written"]
        or edit["activities_built"] != 1
        or edit["files_written"] != 1
    ):
        raise RuntimeError("Incremental invalidation failed")
    result = {
        "units": units,
        "cold": cold,
        "unchanged": hot,
        "one_edit": edit,
        "model_api_tokens": 0,
        "bytes": sum(p.stat().st_size for p in dest.rglob("*") if p.is_file()),
    }
    if compare:
        fresh = root / "fresh"
        result["fresh"] = build(fresh)
        if inventory(fresh) != inventory(dest):
            raise RuntimeError("Fresh build differs")
        result["matches_clean"] = True
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--units", type=int, default=100)
    parser.add_argument("--problems", type=int, default=8)
    parser.add_argument("--compare", action="store_true")
    options = parser.parse_args()
    if options.units < 1 or options.problems < 1:
        parser.error("Choose positive unit and problem counts")
    with TemporaryDirectory() as folder:
        print(
            json.dumps(
                run(Path(folder), options.units, options.problems, options.compare), indent=2
            )
        )
