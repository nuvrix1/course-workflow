"""Build the public course site in a new directory outside this checkout."""

import argparse
import json
import os
import re
import sys
from html import escape, unescape
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from courseflow.common import digest, file_hash, inside, require, separate
from tools import release

COURSES = ("ece210", "ece313", "ece110", "math416")
COMPILED = {"ece110", "math416"}
LANDING = ("index.html", "site.css", "site.js", "social-preview.png")
HOME = "https://nuvrix1.github.io/course-workflow/"
PREVIEWS = {
    "ece110": (
        "Independently authored study guide for UIUC ECE 110. Explore electronics with "
        "circuit diagrams, interactive graphs and practice problems.",
        "ECE 110 · Introduction to Electronics. A 9 V supply drives 3 mA through a "
        "1 kΩ and a 2 kΩ resistor in series. The output across the second resistor is 6 V.",
    ),
    "math416": (
        "Independently authored study guide for UIUC MATH 416. Study linear algebra with "
        "vector diagrams, calculations and proofs to compare with worked solutions.",
        "MATH 416 · Abstract Linear Algebra. Projecting the vector (3, 4) onto the x-axis "
        "gives (3, 0) and a perpendicular residual of length 4.",
    ),
    "ece210": (
        "Independently authored study guide for UIUC ECE 210. Explore circuits, signals and "
        "filters with silent animations, interactive experiments and practice problems.",
        "ECE 210 · Circuits and Signals. An RC low-pass filter reduces the amplitude of a "
        "sine wave and delays its peaks.",
    ),
    "ece313": (
        "Independently authored study guide for UIUC ECE 313. Explore random variables and "
        "distributions with interactive graphs, silent animations and practice problems.",
        "ECE 313 · Probability with Engineering Applications. The shaded right tail of a "
        "standard normal curve shows that the probability of exceeding 1 is about 0.159.",
    ),
}
REQUIRED = ("index.html", "LICENSE", "LICENSE-content.txt", "assets/nunito-OFL.txt")
# Serve the reader, printable lessons, captions and notices only. The Pages
# index gets sharing tags, so the offline build manifest would be invalid here.
COMPILED_REQUIRED = ("index.html", "LICENSE.txt", "CREDITS.txt", "assets/OFL.txt", "assets/nunito.woff2")
COMPILED_STATIC = re.compile(
    r"index\.html|LICENSE\.txt|CREDITS\.txt|(?:pages|print)/[a-z0-9-]+\.html|"
    r"media/[a-z0-9-]+\.vtt|assets/(?:(?:units|calculator|core|lab|player|practice)\.js|"
    r"course\.css|models\.(?:js|css)|engineering(?:-player|-practice)?\.css|nunito\.woff2|OFL\.txt)"
)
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


def preview_path(course):
    return f"previews/{course}.png"


def preview_index(data, key):
    """Insert sharing metadata only in a verified Pages copy of an outline."""
    head, marker, rest = data.decode("utf-8").partition("</head>")
    titles = re.findall(r"<title>([^<]+)</title>", head)
    require(marker and "</head>" not in rest and len(titles) == 1, f"Unexpected head in {key}")
    require(
        not re.search(
            r'''<meta\b[^>]*\b(?:name|property)\s*=\s*["'](?:description|og:|twitter:)''', head, re.I
        ),
        f"Duplicate preview metadata in {key}",
    )
    title = unescape(titles[0])
    description, alt = PREVIEWS[key]
    image = HOME + preview_path(key)
    fields = {
        "description": description,
        "og:type": "website",
        "og:site_name": "Course Workflow",
        "og:url": HOME + key + "/",
        "og:title": title,
        "og:description": description,
        "og:image": image,
        "og:image:type": "image/png",
        "og:image:width": "1280",
        "og:image:height": "640",
        "og:image:alt": alt,
        "twitter:card": "summary_large_image",
        "twitter:title": title,
        "twitter:description": description,
        "twitter:image": image,
        "twitter:image:alt": alt,
    }
    tags = []
    for name, content in fields.items():
        attr = "property" if name.startswith("og:") else "name"
        tags.append(f'<meta {attr}="{name}" content="{escape(content)}">\n')
    result = (head + "".join(tags) + marker + rest).encode("utf-8")
    release.scan_text(f"{key}/index.html", result)
    return result


def copy_checked(checks, name, target, *, preview=None):
    data = read_checked(checks, name)
    if preview:
        data = preview_index(data, preview)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as out:
        out.write(data)
    return digest(data) if preview else checks[name]


def verify(site, expected):
    """Check the exact set of published paths and file hashes."""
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
        site = Path(folder) / "site"
        expected = {name: copy_checked(checks, "pages/" + name, site / name) for name in LANDING}
        for course in COURSES:
            prefix = f"examples/{course}/"
            require(prefix in release.EDITIONS, f"Missing edition pin for {course}")
            if course in COMPILED:
                prefix += "site/"
                allowed, notices = COMPILED_STATIC, COMPILED_REQUIRED
            else:
                allowed, notices = STATIC, REQUIRED
            image = preview_path(course)
            expected[image] = copy_checked(checks, "pages/" + image, site / image)
            for name in checks:
                if name.startswith(prefix):
                    rel = name.removeprefix(prefix)
                    if allowed.fullmatch(rel):
                        key = f"{course}/{rel}"
                        preview = course if rel == "index.html" else None
                        expected[key] = copy_checked(checks, name, site / key, preview=preview)
            for required in notices:
                require(f"{course}/{required}" in expected, f"Missing {required} for {course}")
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
