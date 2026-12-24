"""Run with python -m courseflow from a clean checkout."""

import argparse
import shutil
import sys
from pathlib import Path

from . import __version__, assets, evidence, materials, packs, templates, usage
from .build import compile_course
from .catalog import read_course
from .checks import MANIFEST, check_site, inventory
from .common import EXAMPLES, PACKAGE, Problem, require, separate, serial
from .output import archive
from .server import server

PILOTS = ("ece210", "ece313")


def directory(command, name):
    command.add_argument(name, type=Path)


def options():
    parser = argparse.ArgumentParser(prog="courseflow", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    actions = parser.add_subparsers(dest="action", required=True)
    init = actions.add_parser("init", help="Copy an editable pilot into a fresh project")
    directory(init, "project")
    init.add_argument(
        "--template",
        choices=("starter", "demo", "workbook", *PILOTS),
        default="starter",
        help="Choose a project to copy. The engineering pilots require a repository checkout.",
    )
    fetch = actions.add_parser("assets", help="Download pinned public speech and type assets")
    directory(fetch, "destination")
    fetch.add_argument("--only", choices=("voice", "font"))
    for name, title in (("demo", "Build the fictional course"), ("build", "Build a local course")):
        run = actions.add_parser(name, help=title)
        if name == "build":
            directory(run, "project")
        directory(run, "destination")
        run.add_argument("--cache", type=Path, help="Private work directory")
        voice = run.add_mutually_exclusive_group()
        voice.add_argument("--voice", type=Path, help="Use an installed public speech model")
        voice.add_argument("--takes", type=Path, help="Reuse a complete local take pack")
        run.add_argument("--font", type=Path, help="Use installed Nunito assets")
        run.add_argument(
            "--strict", action="store_true", help="Stop publication on quality warnings"
        )
        run.add_argument(
            "--fresh", action="store_true", help="Regenerate pages, retaining the speech cache"
        )
    lint = actions.add_parser("lint", help="Validate content and review links")
    directory(lint, "project")
    check = actions.add_parser("check", help="Verify a generated site independently")
    directory(check, "site")
    serve = actions.add_parser("serve", help="Serve only the generated files on loopback")
    directory(serve, "site")
    serve.add_argument("--port", type=int, default=8000)
    pack = actions.add_parser("pack", help="Create a deterministic ZIP of a verified site")
    directory(pack, "site")
    directory(pack, "archive")
    takes = actions.add_parser("pack-takes", help="Export just the current synthetic readings")
    directory(takes, "cache")
    directory(takes, "archive")
    takes.add_argument("--font", type=Path, help="Include pinned Nunito and its license")
    ingest = actions.add_parser("index", help="Index private materials and cache their text")
    directory(ingest, "materials")
    directory(ingest, "workspace")
    ingest.add_argument("--size", type=int, default=3200)
    packet = actions.add_parser("packet", help="Prepare a bounded private selection of excerpts")
    directory(packet, "workspace")
    directory(packet, "destination")
    packet.add_argument("--focus", required=True)
    packet.add_argument("--ids", nargs="+", default=[])
    packet.add_argument("--bytes", type=int, default=16000)
    packet.add_argument("--count", type=int, default=6)
    coverage = actions.add_parser("coverage", help="Reconcile sources, slides and checked keys")
    directory(coverage, "project")
    directory(coverage, "workspace")
    coverage.add_argument("--start", action="store_true")
    bank = actions.add_parser("bank", help="Convert the exercise CSV template to an activity")
    directory(bank, "source")
    directory(bank, "destination")
    bank.add_argument("--title", required=True)
    bank.add_argument("--minutes", type=int, default=0)
    cost = actions.add_parser(
        "budget", help="Measure input size and local reuse without model calls"
    )
    directory(cost, "project")
    cost.add_argument("--cache", type=Path)
    route = actions.add_parser("route", help="Summarize a unit without opening its sources")
    directory(route, "project")
    route.add_argument("unit", nargs="?")
    route.add_argument("--details", action="store_true")
    timeline = actions.add_parser(
        "timeline", help="Inspect speech, holds and reveals in a built clip"
    )
    directory(timeline, "site")
    timeline.add_argument("activity")
    timeline.add_argument("slide")
    timeline.add_argument("--start", type=float, default=0)
    timeline.add_argument("--end", type=float)
    costs = actions.add_parser("costs", help="Record or reserve external model usage locally")
    directory(costs, "ledger")
    costs.add_argument("--target", type=int, help="Validation token target for this ledger")
    costs.add_argument("--ceiling", type=int, help="Maximum validation tokens for reservations")
    costs.add_argument("--lane", choices=usage.LANES)
    costs.add_argument("--task")
    event = costs.add_mutually_exclusive_group()
    event.add_argument("--reserve", type=int)
    event.add_argument("--record", action="store_true")
    event.add_argument("--cancel", action="store_true")
    costs.add_argument("--input", type=int, default=0)
    costs.add_argument("--cached-input", type=int, default=0)
    costs.add_argument("--output", type=int, default=0)
    costs.add_argument("--usd")
    return parser


def run(args):
    choice = args.action
    if choice == "costs":
        event = None
        if args.reserve is not None or args.cancel or args.record:
            require(args.lane and args.task, "Supply --lane and --task")
            event = {"lane": args.lane, "task": args.task}
            if args.record:
                event.update(
                    kind="record",
                    input=args.input,
                    cached_input=args.cached_input,
                    output=args.output,
                    usd=args.usd,
                )
            elif args.cancel:
                event.update(kind="cancel")
            else:
                event.update(kind="reserve", tokens=args.reserve)
        return usage.ledger(args.ledger, target=args.target, ceiling=args.ceiling, event=event)
    if choice == "route":
        return evidence.route(args.project, args.unit, details=args.details)
    if choice == "timeline":
        return evidence.audit_timeline(args.site, args.activity, args.slide, args.start, args.end)
    if choice == "budget":
        return evidence.budget(args.project, args.cache)
    if choice == "bank":
        import json

        from .catalog import check_title
        from .common import save

        check_title(args.title)
        require(args.minutes >= 0, "Use a nonnegative solving time")
        require(
            args.destination.suffix == ".json" and not args.destination.exists(),
            "Choose a new activity JSON file",
        )
        slides = templates.import_table(args.source)
        data = {"title": args.title, "solve": args.minutes, "slides": slides}
        save(
            args.destination, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        )
        return {"slides": len(slides)}
    if choice == "index":
        return materials.index(args.materials, args.workspace, args.size)
    if choice == "packet":
        return materials.packet(
            args.workspace,
            args.destination,
            args.focus,
            ids=args.ids,
            limit=args.bytes,
            count=args.count,
        )
    if choice == "coverage":
        return materials.source_map(args.project, args.workspace, start=args.start)
    if choice == "init":
        separate(args.project, PACKAGE.parent)
        require(
            not args.project.exists() and not args.project.is_symlink(),
            "Choose a new project folder",
        )
        if args.template in PILOTS:
            origin = PACKAGE.parent / "examples" / "pilots" / args.template
            require(
                (PACKAGE.parent / "convert-course").is_dir() and origin.is_dir(),
                f"Run python -m courseflow init from the repository root for {args.template}. "
                "The installed package omits the engineering examples.",
            )
        else:
            origin = EXAMPLES / args.template
        course = read_course(origin)
        (args.project / "activities").mkdir(parents=True)
        tables = sorted({f for paths in course.sheets.values() for f in paths})
        for path in ["course.json", *(f"activities/{a}.json" for a in course.activities), *tables]:
            (args.project / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origin / path, args.project / path)
        return {"project": str(args.project)}
    if choice == "assets":
        separate(args.destination, PACKAGE.parent)
        assets.install(args.destination, voice=args.only != "font", font=args.only != "voice")
        return {"assets": str(args.destination)}
    if choice in ("build", "demo"):
        root = EXAMPLES / "demo" if choice == "demo" else args.project
        report = compile_course(
            root,
            args.destination,
            cache=args.cache,
            voice=args.voice,
            takes=args.takes,
            font=args.font,
            strict=args.strict,
            fresh=args.fresh,
        )
        report.pop("takes")
        report["entry"] = str(args.destination / "index.html")
        return report
    if choice == "lint":
        course = read_course(args.project)
        return {
            "activities": len(course.activities),
            "units": len(course.units),
            "warnings": course.warnings,
        }
    if choice == "check":
        return check_site(args.site)
    if choice == "serve":
        require(0 <= args.port < 65536, "Use a valid port")
        with server(args.site, args.port) as http:
            print(f"http://127.0.0.1:{http.server_port}/", flush=True)
            try:
                http.serve_forever()
            except KeyboardInterrupt:
                pass
        return
    if choice == "pack":
        record = inventory(args.site)
        check_site(args.site, checked=record)
        archive(args.site, [*record["files"], MANIFEST], args.archive)
        return {"archive": str(args.archive)}
    if choice == "pack-takes":
        return packs.export(args.cache, args.archive, args.font)


def main(argv=None):
    parser = options()
    try:
        result = run(parser.parse_args(argv))
        if result is not None:
            print(serial(result, pretty=True))
            if (
                isinstance(result, dict)
                and isinstance(result.get("issues"), list)
                and result["issues"]
            ):
                return 1
        return 0
    except (Problem, OSError, ValueError) as e:
        print(f"courseflow — {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
