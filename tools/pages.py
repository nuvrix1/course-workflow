"""Build the public course site in a new directory outside this checkout."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from courseflow.assets import FONT_FILES
from courseflow.build import compile_course
from courseflow.checks import MANIFEST, check_site, inventory
from courseflow.common import digest, file_hash, inside, require, separate
from tools import release

COURSES = ("ece210", "ece313")
LANDING = ("index.html", "site.css", "site.js", "social-preview.png")
REQUIRED = ("index.html", "LICENSE", "LICENSE-content.txt", "assets/nunito-OFL.txt")
PILOT_STYLES = {
    "assets/engineering.css",
    "assets/engineering-player.css",
    "assets/engineering-practice.css",
}
STATIC = re.compile(
    r"index\.html|LICENSE|LICENSE-content\.txt|pages/u[0-9]{2}\.html|"
    r"media/[a-zA-Z0-9_-]+\.(?:mp4|vtt)|assets/(?:[a-z]+\.(?:css|js)|"
    r"nunito\.woff2|nunito-OFL\.txt|boards/[a-zA-Z0-9_-]+\.webp|figures/[a-zA-Z0-9_-]+\.svg)"
)


def read_checked(checks, name):
    require(name in checks, f"Unreviewed input {name}")
    source = inside(ROOT, name)
    require(source.stat().st_nlink == 1, f"Hard link at {name}")
    data = source.read_bytes()
    require(digest(data) == checks[name], f"Input changed during build at {name}")
    return data


def copy_checked(checks, name, target):
    data = read_checked(checks, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        out.write(data)
    return checks[name]


def pilot_font(checks, course):
    # Reuse the reviewed edition's bytes under the names used by the player.
    prefix = f"examples/{course}/"
    require(prefix in release.EDITIONS, f"Missing edition pin for {course}")
    font = {
        "assets/nunito.woff2": read_checked(checks, prefix + "assets/nunito.woff2"),
        "assets/OFL.txt": read_checked(checks, prefix + "assets/nunito-OFL.txt"),
    }
    require({name: digest(data) for name, data in font.items()} == FONT_FILES, "Unexpected font")
    return font


def pilot(checks, course, scratch, target):
    # Isolate the compiler from any unlisted activity, table or figure in the checkout.
    project = scratch / course
    prefix = f"examples/pilots/{course}/"
    for name in checks:
        if name.startswith(prefix):
            rel = name.removeprefix(prefix)
            if rel == "course.json" or re.fullmatch(r"activities/[a-z0-9-]+\.json", rel):
                copy_checked(checks, name, project / rel)

    report = compile_course(
        project,
        target,
        cache=scratch / f"{course}-cache",
        font=pilot_font(checks, course),
        strict=True,
        fresh=True,
    )
    record = inventory(target)
    counts = check_site(target, checked=record)
    require(record["id"] == f"{course}-pilot", "Unexpected pilot")
    require(report["voice"] == "silent" and not counts.get("voiced"), "Expected silent pilot")
    files = {**record["files"], MANIFEST: file_hash(target / MANIFEST)}
    require(files.get("LICENSE.txt") == checks["LICENSE"], "Missing or changed player license")
    require(PILOT_STYLES <= files.keys(), "Missing engineering stylesheet")
    require(FONT_FILES.items() <= files.items(), "Missing or changed pilot font or license")
    for name, code in files.items():
        if name == "assets/nunito.woff2":
            continue  # The single reviewed binary was checked against the pin above.
        require(not name.endswith((".wav", ".png", ".woff2")), f"Unexpected binary {name}")
        if name.startswith("assets/") and name not in ("assets/units.js", "assets/OFL.txt"):
            source = "courseflow/web/" + Path(name).name
            require(checks.get(source) == code, f"Unreviewed player asset {name}")
        release.scan_text(name, inside(target, name).read_bytes())
    return files


def verify(site, expected):
    """Recount and hash the complete staged site, including both pilot manifests."""
    require(site.is_dir() and not site.is_symlink(), "Expected an ordinary site directory")
    folders = {p.as_posix() for name in expected for p in Path(name).parents}
    actual = {}
    for path in site.rglob("*"):
        name = path.relative_to(site).as_posix()
        require(not path.is_symlink(), f"Link in site at {name}")
        if path.is_dir():
            require(name in folders, f"Extra directory {name}")
        else:
            require(
                name in expected and path.is_file() and path.stat().st_nlink == 1,
                f"Unexpected site file {name}",
            )
            actual[name] = file_hash(path)
    require(actual == expected, "Missing or changed site files")
    return {"files": len(actual), "site_sha256": digest(actual)}


def new_target(path):
    # Check both sides of collapsing "..", even if an intermediate directory is missing.
    target = Path(os.path.abspath(path))
    for candidate in (path, target):
        paths = (*reversed(candidate.parents), candidate)
        require(not any(p.is_symlink() for p in paths), "Output cannot use links")
    require(not target.exists(), "Choose a new output directory")
    separate(ROOT, target)
    return target


def build(destination):
    destination = new_target(Path(destination).absolute())
    checks = release.collect(ROOT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as folder:
        scratch = Path(folder)
        site = scratch / "site"
        expected = {name: copy_checked(checks, "pages/" + name, site / name) for name in LANDING}
        for course in COURSES:
            prefix = f"examples/{course}/"
            require(prefix in release.EDITIONS, f"Missing edition pin for {course}")
            for name in checks:
                if name.startswith(prefix):
                    rel = name.removeprefix(prefix)
                    if STATIC.fullmatch(rel):
                        key = f"{course}/{rel}"
                        expected[key] = copy_checked(checks, name, site / key)
            for required in REQUIRED:
                require(f"{course}/{required}" in expected, f"Missing {required} for {course}")
            output = f"pilots/{course}"
            files = pilot(checks, course, scratch, site / output)
            expected.update({f"{output}/{name}": code for name, code in files.items()})
        result = verify(site, expected)
        new_target(destination)
        site.rename(destination)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    try:
        print(json.dumps(build(parser.parse_args().destination), indent=2))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
