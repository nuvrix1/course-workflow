"""Independent reproduction from a new folder, a new subject and locked-out networking.

Use a source ZIP or a fresh copy of the toolkit. The fixture does not import it.
The optional voice mode reads only the public asset set specified on the command line.
"""

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        value if isinstance(value, str) else json.dumps(value, indent=2), encoding="utf-8"
    )


def materials(raw):
    write(
        raw / "handbook.md",
        """# Hanging a signal chain

Between two supports, repeated plain links alternate with painted ones.
An open chain made of seven plain links starts and ends with paint.
The closed version has no ends. Check a proposed supply list before assembly.
""",
    )
    write(
        raw / "key.txt",
        "On a ring of eighteen plain links, add one painted link per gap. "
        "In a straight chain of eighteen with both ends painted, add nineteen.",
    )
    write(
        raw / "catalog.html",
        "<p>Two separate open chains need four painted ends.</p>"
        "<textarea>WITHHELD-DRAFT-ONLY</textarea>",
    )


def teaching(project):
    unit = {
        "id": "endpoints",
        "title": "Endpoints and gaps",
        "goal": "Choose a count for an unfamiliar arrangement and defend the boundary case.",
        "prelecture": "links",
        "checkpoint": "loop",
        "homework": "supply",
    }
    write(
        project / "course.json",
        {
            "schema": 1,
            "id": "chain-shed",
            "title": "Signal chain workshop",
            "edition": "pilot",
            "sections": [{"id": "assembly", "title": "Chain assembly", "units": [unit]}],
        },
    )
    write(
        project / "activities/links.json",
        {
            "title": "Joining plain links",
            "slides": [
                {
                    "kind": "board",
                    "id": "gap",
                    "title": "Spaces between links",
                    "alt": "Four plain links in a line with a gap between each neighboring pair.",
                    "cues": [
                        {
                            "id": "count",
                            "label": "Start with the gaps",
                            "say": "Lay four plain links on a bench. Leave space between neighbors. How many spaces can you point to?",
                            "write": "Four plain links",
                            "predict": True,
                            "at": "four",
                        },
                        {
                            "id": "between",
                            "label": "Interior spaces",
                            "say": "Start at the left. Each step to a new link gives one space. Three steps give three spaces.",
                            "write": "Three interior spaces",
                            "at": "three steps",
                            "keep": 1,
                            "answer": True,
                        },
                        {
                            "id": "ends",
                            "label": "Adding two ends",
                            "say": "Put a painted link in each space. Then add one painted link at each end. Three plus two gives five.",
                            "formula": "3 + 2 = 5",
                            "at": "three plus",
                            "keep": 2,
                        },
                    ],
                },
                {
                    "kind": "problem",
                    "id": "change",
                    "title": "One additional plain link",
                    "parts": [
                        {
                            "id": "after",
                            "prompt": "Keep both ends painted. If we add one plain link, how many extra painted links will we need?",
                            "fields": [
                                {
                                    "id": "extra",
                                    "type": "choice",
                                    "label": "Added paint",
                                    "choices": {"one": "One", "two": "Two", "none": "None"},
                                    "key": "one",
                                }
                            ],
                            "solution": "One new interior space appears. Both painted ends remain.",
                        }
                    ],
                },
            ],
        },
    )
    write(
        project / "activities/loop.json",
        {
            "title": "Closing a chain",
            "solve": 2,
            "slides": [
                {
                    "kind": "problem",
                    "id": "ring",
                    "title": "A ring of four plain links",
                    "parts": [
                        {
                            "id": "circle",
                            "prompt": "Make a ring that alternates colors. Four plain links are ready. How many painted links will you need?",
                            "fields": [
                                {
                                    "id": "count",
                                    "type": "number",
                                    "label": "Painted links",
                                    "key": 4,
                                    "abs": 0,
                                    "rel": 0,
                                }
                            ],
                            "note": "Reasoning (optional)",
                            "hint": "Choose a starting link. Count gaps until you return to it.",
                            "review": [
                                {"label": "Review the straight case", "target": "links/gap/between"}
                            ],
                            "solution": "Each plain link has one gap after it, even the last. The four gaps take four painted links.",
                        }
                    ],
                }
            ],
        },
    )
    columns = "slide,title,stem,part,prompt,field,label,type,answer,unit,choices,feedback,hint,solution,rubric"
    common = [
        "chains",
        "Two short open chains",
        "Eighteen plain links are divided between two nonempty alternating chains. All four ends must be painted.",
        "order",
        "Enter the minimum order of painted links and the number left if supplied with twenty-three.",
    ]
    rows = [["needed", "Order quantity", "20"], ["unused", "Unused links", "3"]]
    table = project.parent / "data.csv"
    with table.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns.split(","))
        for ident, label, value in rows:
            writer.writerow(
                common
                + [
                    ident,
                    label,
                    "number",
                    value,
                    "links",
                    "",
                    "Count the ends of both chains.",
                    "Try two different splits.",
                    "Each open chain needs one more painted link than plain links. Eighteen plus two is twenty. Three remain.",
                    "",
                ]
            )
    return table


def run(root, source, python, voice):
    started = perf_counter()
    kit = root / "kit"
    if source.is_dir():
        # Only copy shipped sources. Deliberately exclude work, media and caches.
        for name in ("courseflow", "convert-course", "templates", "docs", "tests", "tools"):
            shutil.copytree(
                source / name, kit / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
            )
        for name in ("LICENSE", "README.md", "requirements.txt", "requirements-voice.txt"):
            shutil.copyfile(source / name, kit / name)
    else:
        with ZipFile(source) as bundle:
            for name in bundle.namelist():
                if not (kit / name).resolve().is_relative_to(kit.resolve()):
                    raise ValueError("Unsafe ZIP member")
            bundle.extractall(kit)
    home = root / "empty"
    home.mkdir()
    env = {
        "HOME": str(home),
        "TMPDIR": str(home),
        "PATH": os.defpath,
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "LC_ALL": "C.UTF-8",
        "PYTHONNOUSERSITE": "1",
    }
    # -I rules out user-site and PYTHONPATH. The no-voice path also excludes site packages.
    bootstrap = """
import os,runpy,sys
def isolate(event,args):
    if event.startswith('socket.') and event not in ('socket.__new__',):
        raise RuntimeError('Networking attempted in clean build')
sys.addaudithook(isolate)
sys.path.insert(0,os.getcwd())
runpy.run_module('courseflow',run_name='__main__')
"""

    def cli(*args):
        command = [python, "-B", "-I", *([] if voice else ["-S"]), "-c", bootstrap, *map(str, args)]
        result = subprocess.run(
            command,
            env=env,
            check=False,
            cwd=kit,
            capture_output=True,
            encoding="utf-8",
            timeout=360,
        )
        if result.returncode:
            raise ValueError(result.stderr[-1200:])
        return json.loads(result.stdout)

    raw, project, review = root / "source", root / "new-project", root / "private"
    materials(raw)
    first = cli("index", raw, review)
    if first["issues"] or first["files"] != 3:
        raise ValueError("Missing source material")
    cli("packet", review, review / "focus.json", "--focus", "compare chains and painted gaps")
    table = teaching(project)
    cli(
        "bank",
        table,
        project / "activities/supply.json",
        "--title",
        "Chain order",
        "--minutes",
        "6",
    )
    cli("lint", project)
    cli("coverage", project, review, "--start")
    evidence = json.loads((review / "coverage-start.json").read_text())
    for name, targets in {
        "handbook.md": ["links/gap", "links/change", "loop/ring"],
        "catalog.html": ["supply/chains"],
        "key.txt": ["supply/chains"],
    }.items():
        evidence["materials"][name].update(rights="owned", use="adapt", destinations=targets)
    for target, check in evidence["checks"].items():
        check["evidence"] = {
            "links/change/after": "Compare five and six painted links for four and five plain links.",
            "loop/ring/circle": "List four directed gaps clockwise.",
            "supply/chains/order": "Splits of six and twelve or nine and nine both give twenty. Subtract from stock.",
        }[target]
    write(review / "coverage.json", evidence)
    cli("coverage", project, review)
    if "WITHHELD" in (review / "focus.json").read_text():
        raise ValueError("Draft escaped the importer")
    site = root / "output"
    flags = ["--voice", voice, "--font", voice] if voice else []
    result = cli("build", project, site, *flags)
    after = cli("build", project, site, *flags)
    summary = cli("check", site)
    cli("pack", site, root / "clean-course.zip")
    if after["totals"]["files_written"] != 0 or summary["fields"] != 4:
        raise ValueError("The expected independent tasks were not reproduced")
    for path in site.rglob("*"):
        if path.is_file():
            data = path.read_bytes()
            if any(
                key in data
                for key in (
                    b"WITHHELD",
                    b"handbook.md",
                    b"coverage.json",
                    b"lantern-basin",
                    str(root).encode(),
                )
            ):
                raise ValueError("Unreviewed output")
    return {
        "files": first["files"],
        "checks": summary,
        "warnings": result["warnings"],
        "second_build_written": after["totals"]["files_written"],
        "archive_sha256": hashlib.sha256((root / "clean-course.zip").read_bytes()).hexdigest(),
        "elapsed_seconds": round(perf_counter() - started, 2),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--voice", type=Path)
    parser.add_argument(
        "--keep", type=Path, help="Use a new private directory instead of a disposable one"
    )
    opt = parser.parse_args()
    if opt.keep:
        opt.keep.mkdir(parents=True, exist_ok=False, mode=0o700)
        print(
            json.dumps(
                run(
                    opt.keep.resolve(),
                    opt.source.resolve(),
                    opt.python,
                    opt.voice.resolve() if opt.voice else None,
                ),
                indent=2,
            )
        )
    else:
        with TemporaryDirectory() as directory:
            print(
                json.dumps(
                    run(
                        Path(directory),
                        opt.source.resolve(),
                        opt.python,
                        opt.voice.resolve() if opt.voice else None,
                    ),
                    indent=2,
                )
            )
