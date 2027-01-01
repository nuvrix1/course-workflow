"""Compile a reviewed catalog to a portable course with a private build graph."""

import csv
import io
import time
from collections import Counter
from pathlib import Path

from . import engineering, html, packs
from .assets import FONT_FILES, model_files, typeface, typeface_files
from .catalog import read_course
from .checks import check_public_credit, check_site
from .common import (
    PACKAGE,
    WEB,
    Problem,
    digest,
    file_hash,
    inside,
    license_text,
    load,
    require,
    separate,
    serial,
    write_json,
)
from .output import Output, exclusive
from .timeline import produce, vtt
from .voice import PROFILE, Narrator, respell, wav

STATIC = ("course.css", *(f"{name}.js" for name in html.SCRIPTS))


def safe_picture(source):
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise Problem("Install Pillow to publish raster figures") from exc
    with Image.open(source, formats=("JPEG", "PNG")) as raw:
        require(
            raw.width * raw.height <= 24_000_000 and getattr(raw, "n_frames", 1) == 1,
            "Use one still image up to 24 megapixels",
        )
        image = ImageOps.exif_transpose(raw).convert("RGBA")
        clean = Image.frombytes("RGBA", image.size, image.tobytes())
        # PNG keeps the color channels even where alpha hides the entire pixel.
        hidden = clean.getchannel("A").point(lambda a: 0 if a else 255)
        clean.paste((0, 0, 0, 0), mask=hidden)
        result = io.BytesIO()
        clean.save(result, format="PNG")
    return result.getvalue()


def project_notices(course):
    """Keep teaching credits and the model code license with every copy."""
    family = course.data.get("noteModels")
    license_data = license_text()
    if family:
        author = "Introduction to Electronics" if family == "electronics" else "Abstract Linear Algebra"
        attribution = f"Copyright (c) 2026 {author} contributors\n"
        license_data = license_data.replace(
            b"\n\nPermission is hereby", b"\n" + attribution.encode() + b"\nPermission is hereby"
        )
    credits = [
        "The course player uses the MIT License in LICENSE.txt.",
        course.data.get(
            "contentNotice", "Course content and third-party material retain their own rights."
        ),
    ]
    if family:
        project = "ece110" if family == "electronics" else "math416"
        credits.append(
            f"Notes models by {author} contributors. Code under MIT. Original examples "
            "and illustrations under CC BY 4.0 https://creativecommons.org/licenses/by/4.0/\n"
            f"Source https://github.com/nuvrix1/course-workflow/tree/main/examples/{project}/source"
        )
    return license_data, credits


def static_files(output, course, font, voiced):
    outline = io.StringIO()
    rows = csv.writer(outline, lineterminator="\n")
    rows.writerow(("unit", "title", "stage", "page", "print"))
    for u in course.units:
        for kind, stage in (
            ("prelecture", "lesson"),
            ("checkpoint", "checkpoint"),
            ("homework", "practice"),
        ):
            key = u[kind]
            label = u["title"]
            if label.lstrip()[:1] in ("=", "-", "+", "@"):
                label = "'" + label
            rows.writerow((u["id"], label, stage, f"pages/{key}.html", f"print/{key}.html"))
    output.put("outline.csv", outline.getvalue())
    units = [[u["id"], u["title"]] for u in course.units]
    output.put("assets/units.js", "const CourseUnits = " + serial({"units": units}) + ";\n")
    for name in STATIC + (engineering.STYLES if course.engineering else ()):
        output.put("assets/" + name, (WEB / name).read_bytes())
    for name, data in model_files(course.root, course.data.get("noteModels")).items():
        output.put("assets/" + name, data)
    license_data, credits = project_notices(course)
    output.put("LICENSE.txt", license_data)
    if voiced:
        credits.append(
            "Synthetic narration created locally with Kokoro-82M v1.0 "
            "(hexgrad, ONNX Community, Apache-2.0). No model is distributed here. "
            "Model card and upstream credits at https://huggingface.co/hexgrad/Kokoro-82M"
        )
    if font:
        for name, data in (font if isinstance(font, dict) else typeface(font)).items():
            output.put(name, data)
        credits.append("Nunito by the Nunito Project Authors. See assets/OFL.txt.")
    used = set()
    for activity in course.activities.values():
        for slide in activity["slides"]:
            for item in [
                slide,
                *slide.get("parts", []),
                *slide.get("scene", {}).get("items", {}).values(),
            ]:
                for prop in ("figure", "solutionFigure"):
                    if prop in item:
                        used.add(item[prop])
    paths = {}
    for name in sorted(used):
        figure = course.figures[name]
        check_public_credit(figure["credit"], f"credit for figure {name}")
        path = inside(course.root, figure["file"])
        data = safe_picture(path)
        dest = "figures/" + digest(data) + ".png"
        if dest not in paths.values():
            output.put(dest, data)
        paths[name] = dest
        credits.append(f"{dest} — {figure['credit']}")
    output.put("CREDITS.txt", "\n\n".join(credits) + "\n")
    return paths


def render(output, course, aid, paths, routes, font, narrator):
    before = len(output.order)
    narrator.used.clear()
    stats = {
        "required_ms": 0,
        "optional_ms": 0,
        "warnings": [],
        "films": {},
        "solve_minutes": course.activities[aid].get("solve", 0),
    }
    media = {}
    for slide in course.activities[aid]["slides"]:
        if slide["kind"] != "film":
            continue
        sid = slide["id"]
        try:
            film = produce(slide, narrator, course.lexicon)
        except Problem as e:
            raise Problem(f"{aid}/{sid} — {e}") from e
        base = aid + "--" + sid
        film.timeline["base"] = base
        media[sid] = {"base": base, "timeline": film.timeline, "voiced": narrator.voiced}
        stats["warnings"].extend(f"{aid}/{sid}/{w}" for w in film.warnings)
        stats["films"][sid] = film.audit
        optional = slide.get("optional") or course.kinds[aid] in ("notes", "practice")
        stats["optional_ms" if optional else "required_ms"] += film.timeline["duration"]
        output.put(f"media/{base}.vtt", vtt(film.timeline["captions"]))
        if narrator.voiced:
            output.put(f"media/{base}.wav", wav(film.pcm))
    for folder in ("pages", "print"):
        output.put(
            f"{folder}/{aid}.html",
            html.activity(course, aid, media, paths, routes, font, paper=folder == "print"),
        )
    stats["files"] = {name: output.files[name] for name in output.order[before:]}
    stats["takes"] = sorted(narrator.used)
    return stats


def prepare_cache(cache):
    marker = cache / "workspace.json"
    require(
        not cache.is_symlink() and (not cache.exists() or cache.is_dir()),
        "Choose a separate directory for the build cache",
    )
    cache.mkdir(mode=0o700, parents=True, exist_ok=True)
    if any(cache.iterdir()):
        require(
            marker.is_file()
            and not marker.is_symlink()
            and load(marker) == {"format": "courseflow-cache-1"},
            "Choose an empty cache directory or a Courseflow cache",
        )
    else:
        write_json(marker, {"format": "courseflow-cache-1"})
    require(not (cache / "speech").is_symlink(), "Speech cache cannot be a link")


def compile_course(
    project,
    destination,
    *,
    cache=None,
    voice=None,
    takes=None,
    font=None,
    strict=False,
    fresh=False,
):
    started = time.monotonic()
    source, dest = Path(project), Path(destination)
    cache = Path(cache) if cache else dest.with_name("." + dest.name + ".work")
    require(not (voice and takes), "Use either --voice or --takes")
    separate(source, dest, cache)
    for folder in (voice, takes, None if isinstance(font, dict) else font):
        if folder is not None:
            separate(dest, cache, folder)
    separate(PACKAGE.parent, dest, cache)
    course = read_course(source)
    for field in ("studyNotice", "disclaimer"):
        if field in course.data:
            check_public_credit(course.data[field], field)
    content_notice = course.data.get("contentNotice")
    if content_notice is not None:
        check_public_credit(content_notice, "contentNotice")
    take_code = None
    if takes and takes.is_file():
        included = packs.open_pack(takes, content_notice)
        font = font or included or None
        take_code = file_hash(takes)
    elif takes:
        require(takes.is_dir() and (takes / "speech").is_dir(), "Choose an extracted take pack")
        packs.check_extracted_notices(takes, content_notice)
        fresh = True
    if font is None and course.engineering and (PACKAGE.parent / "convert-course").is_dir():
        bundled = PACKAGE.parent / "examples/ece210/assets"
        if (bundled / "nunito.woff2").is_file():
            font = typeface_files(bundled)
    elif isinstance(font, dict):
        require(
            set(font) == set(FONT_FILES)
            and all(isinstance(font[k], bytes) and digest(font[k]) == v for k, v in FONT_FILES.items()),
            "Use the reviewed Nunito font and license",
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    prepare_cache(cache)
    with (
        Narrator(cache, voice, takes=takes) as narrator,
        exclusive(dest.with_name("." + dest.name + ".lock")),
        exclusive(cache / ".lock"),
        Output(dest, course) as out,
    ):
        paths = static_files(out, course, font, narrator.voiced)
        graph_file = cache / "graph.json"
        old = {}
        if not fresh and graph_file.is_file() and not graph_file.is_symlink():
            try:
                old = load(graph_file)
            except Problem:
                old = {}
        code = digest({p.name: file_hash(p) for p in PACKAGE.glob("*.py")})
        shared = digest(
            [
                code,
                bool(font),
                take_code,
                PROFILE if narrator.voiced else "silent",
                course.data["id"],
                course.data["edition"],
                course.data["title"],
                course.data.get("language"),
                course.data.get("layout"),
                course.data.get("noteModels"),
                course.data.get("disclaimer"),
                # The assignment picker links every unit on every engineering page.
                course.data["sections"] if course.engineering else None,
                {
                    key: course.activities[key]["title"]
                    for key, role in course.kinds.items()
                    if role == "practice"
                } if course.engineering else None,
            ]
        )
        audit_file = cache / "page-checks.json"
        previous = {}
        if not fresh and audit_file.is_file() and not audit_file.is_symlink():
            try:
                audit = load(audit_file)
                if audit["code"] == code and audit["digest"] == digest(audit["pages"]):
                    previous = audit["pages"]
            except (Problem, TypeError, KeyError):
                pass
        graph, times = {}, {}
        totals, methods, all_takes = Counter(), Counter(), set()
        warnings = course.warnings.copy()
        routes = html.route_map(course)
        for aid, info in course.activities.items():
            local = [routes[aid, s["id"]] for s in info["slides"]]
            unit = course.owners[aid][-1]
            labels = [course.activities[key]["title"] for _, key in html.unit_links(unit)]
            pronunciations = [
                respell(c["say"], course.lexicon) for s in info["slides"] for c in s.get("cues", [])
            ]
            reviews = []
            for slide in info["slides"]:
                for part in slide.get("parts", []):
                    methods.update(f["type"] for f in part["fields"])
                    # A linked slide can become a problem while retaining the same target ID.
                    reviews.extend(
                        html.review_link(ref, course, aid, part["id"])
                        for ref in part.get("review", [])
                    )
            figures = {
                name: [path, course.figures[name]]
                for name, path in paths.items()
                if any(
                    name == item.get(k)
                    for slide in info["slides"]
                    for item in (
                        slide,
                        *slide.get("parts", []),
                        *slide.get("scene", {}).get("items", {}).values(),
                    )
                    for k in ("figure", "solutionFigure")
                )
            }
            # JSON object order controls stacking in an SVG and option order
            # in radio groups. Preserve it in dependency signatures.
            source_hash = file_hash(source / "activities" / f"{aid}.json")
            signature = digest(
                [
                    shared,
                    course.unit_numbers[unit["id"]],
                    unit,
                    labels,
                    aid,
                    source_hash,
                    [file_hash(inside(source, p)) for p in course.sheets[aid]],
                    local,
                    reviews,
                    pronunciations,
                    figures,
                ]
            )
            prev = old.get(aid, {}) if isinstance(old, dict) else {}
            if (
                isinstance(prev, dict)
                and prev.get("signature") == signature
                and prev.get("files")
                and prev.get("checksum")
                == digest({k: v for k, v in prev.items() if k != "checksum"})
                and all(name in out.old and out.old[name] == h for name, h in prev["files"].items())
            ):
                for name in prev["files"]:
                    out.copy(name)
                stats = prev
                totals["activities_reused"] += 1
            else:
                stats = render(out, course, aid, paths, routes, font, narrator)
                stats["signature"] = signature
                stats["checksum"] = digest(stats)
                totals["activities_built"] += 1
            all_takes.update(stats["takes"])
            warnings.extend(stats["warnings"])
            times[aid] = stats["required_ms"]
            graph[aid] = stats
            for key in ("required_ms", "optional_ms", "solve_minutes"):
                totals[key] += stats[key]
        out.put("index.html", html.outline(course, times, bool(font)))
        record = out.manifest()
        pages = {}
        totals.update(check_site(out.stage, checked=record, previous=previous, summaries=pages))
        totals["pages_reused"] = sum(pages[k] is previous.get(k) for k in pages)
        totals.update(
            {
                "units": len(course.units),
                "files_written": out.changed,
                "files_reused": out.reused,
                "takes_synthesized": narrator.misses,
                "takes_reused": narrator.hits,
                "activities_reused": 0,
                "activities_built": 0,
            }
        )
        report = {
            "totals": dict(totals),
            "fields": dict(methods),
            "warnings": warnings,
            "voice": "synthetic" if narrator.voiced else "silent",
            "wall_seconds": round(time.monotonic() - started, 3),
            "model_api_tokens": 0,
            "takes": sorted(all_takes),
        }
        if warnings and strict:
            write_json(cache / "issues.json", warnings)
            raise Problem(f"Review {len(warnings)} warnings in {cache / 'issues.json'}")
        out.publish()
        write_json(audit_file, {"code": code, "pages": pages, "digest": digest(pages)})
        write_json(graph_file, graph)
        # Keep pack attribution tied to the successful build, even after later catalog edits.
        write_json(cache / "report.json", {**report, "contentNotice": content_notice})
        return report
