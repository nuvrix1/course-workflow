"""Build or verify a local source archive."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from courseflow.common import Problem, digest, file_hash, inside, require
from courseflow.output import archive

# Tree pins cover relative paths and SHA-256 hashes.
EDITIONS = {
    "examples/ece110/": "0f32e77dd32ea8aec28960a0333e6d0dc17fcd2c3d9a348c5e03c094928211b1",
    "examples/ece210/": "05c5af5503afdb81ac13f0a789ac1d00dd8205efff0d874f129ebb9b92193891",
    "examples/ece313/": "e380fe1a1bca68724d32b9747de6bc6ef128a7c52f7b4081a8b625662dea0182",
    "examples/math416/": "aa4aa8d0b5be80add14cf7b48cc6117966b7b6b855b003f22dd31e2f30e69b4e",
}
PINNED_TREES = {
    **EDITIONS,
    "docs/previews/": "26ace3f22cba92afa0c2b7c695d1ac6105472bef19ebbdf11346acb5cf62bf04",
}
PINNED_FILES = {
    "pages/social-preview.png": "604cd0a9b89f69ed975e223521c8c035b176e94fd03f840efbba5bbca88ff74d",
    "pages/previews/ece110.png": "1dc81cfbb1cde0ccd688af2436651ce76a89190bee1fd47b73c4e5a8d7baa2fc",
    "pages/previews/ece210.png": "97ecd12981ea47fc6d6bef68980af1f4369f6062688551aa0af655bfbf5f259b",
    "pages/previews/ece313.png": "76c1b1d0de2f6dfc6c159d68501be79bd687c7a2db490a91abed804068ddadb5",
    "pages/previews/math416.png": "c23808f415c6df609fe99a34f31f5a0df56816b80331222b3ef4434bee738a37",
}


def listed(rules):
    paths = set()
    for rule in rules:
        if not rule or rule.startswith("#"):
            continue
        require(
            rule.startswith("!/")
            and re.fullmatch(r"[-.A-Za-z0-9_]+(?:/[-.A-Za-z0-9_]+)*/?", rule[2:])
            and not {".", "..", ".git"}.intersection(rule[2:].split("/")),
            "Only explicit relative paths are permitted",
        )
        if not rule.endswith("/"):
            require(rule[2:] not in paths, f"Duplicate source path {rule}")
            paths.add(rule[2:])
    return paths


def admitted(root):
    rules = inside(root, ".gitignore").read_text(encoding="utf-8").splitlines()
    require(rules and rules[0] == "*", "Expected a deny-by-default source allowlist")
    paths = listed(rules[1:])
    require(
        {
            ".gitignore",
            "LICENSE",
            "README.md",
            "tools/release.py",
            "pyproject.toml",
            "examples/.gitignore",
            "examples/.gitattributes",
        } <= paths,
        "Incomplete allowlist",
    )
    rules = inside(root, "examples/.gitignore").read_text(encoding="utf-8").splitlines()
    for name in listed(rules):
        path = "examples/" + name
        require(path.startswith(tuple(EDITIONS)) and path not in paths, f"Unexpected path {path}")
        paths.add(path)
    return paths


def verify_editions(checks):
    for name, pin in PINNED_FILES.items():
        require(checks.get(name) == pin, f"Review changes to {name}")
    for prefix, pin in PINNED_TREES.items():
        files = {k.removeprefix(prefix): v for k, v in checks.items() if k.startswith(prefix)}
        require(digest(files) == pin, f"Review changes to the approved files in {prefix}")


def scan_text(name, content):
    """Flag possible secrets and private paths for review."""
    text = content.decode("utf-8")
    require(
        not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u202a-\u202e\u2066-\u2069]", text),
        f"Non-printing characters in {name}",
    )
    candidates = [text, unquote(text)]
    checks = [
        r"(?i)(?:[/]home/|[/]Users/|[A-Z]:[\\/]Users[\\/])[^ \n]{2,}",
        r"(?i)\b(?:github_pat_[a-z0-9_]{16,}|gh[pousr]_[a-z0-9]{18,}|sk-[a-z0-9_-]{24,})",
        r"[-]{5}BEGIN [A-Z ]*PRIVATE KEY[-]{5}",
        r"\b[A-Za-z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
        r"(?i)https?://[^\s/]+:[^\s/]+@",
        r"(?i)data:(?:audio|video|image|application)/",
        r"[a-zA-Z0-9+/]{260,}={0,2}",
    ]
    for rule in checks:
        require(
            not any(re.search(rule, t) for t in candidates),
            f"Review a possible private or encoded value in {name}",
        )


def collect(root):
    names = admitted(root)
    results = {}
    for name in sorted(names):
        source = inside(root, name)
        raw = source.read_bytes()
        course_asset = name.startswith(tuple(EDITIONS)) and source.suffix in {
            ".mp4", ".webp", ".woff2"
        }
        if not course_asset and name not in PINNED_FILES:
            scan_text(name, raw)
        if name.endswith(".md"):
            for link in re.findall(r"\[[^\]]*\]\(([^ )]+)\)", raw.decode()):
                if link.startswith(("http://", "https://", "#")):
                    continue
                local = (source.parent / unquote(link.split("#")[0])).resolve()
                require(
                    local.is_relative_to(root) and local.exists(),
                    f"Missing documentation link {link} from {name}",
                )
                if local.is_file():
                    require(local.relative_to(root).as_posix() in names, "Link to excluded file")
        results[name] = hashlib.sha256(raw).hexdigest()
    verify_editions(results)
    return results


def verify(path, checks):
    with ZipFile(path) as bundle:
        require(
            not bundle.comment and bundle.namelist() == sorted(checks),
            "Unexpected archive contents",
        )
        for member in bundle.infolist():
            require(
                member.date_time == (1980, 1, 1, 0, 0, 0)
                and not member.extra
                and not member.comment
                and member.external_attr >> 16 == 0o100644,
                "Unexpected metadata",
            )
            require(
                hashlib.sha256(bundle.read(member)).hexdigest() == checks[member.filename],
                f"Changed member {member.filename}",
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--source-zip", type=Path, help="Write a new ZIP outside the checkout"
    )
    group.add_argument(
        "--verify", type=Path, help="Check a ZIP against approved files"
    )
    parser.add_argument(
        "--strict", action="store_true", help="Reject unlisted files"
    )
    options = parser.parse_args()
    checks = collect(ROOT)
    if options.strict:
        for path in ROOT.rglob("*"):
            rel = path.relative_to(ROOT)
            if rel.parts[0] == ".git":
                continue
            require(
                not path.is_symlink() and (path.is_dir() or rel.as_posix() in checks),
                f"Unexpected workspace entry {rel}",
            )
    info = {
        "files": len(checks),
        "source_sha256": hashlib.sha256(json.dumps(checks, sort_keys=True).encode()).hexdigest(),
    }
    if options.source_zip:
        archive(ROOT, checks, options.source_zip)
    path = options.source_zip or options.verify
    if path:
        verify(path, checks)
        info["zip_sha256"] = file_hash(path)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, Problem, ValueError) as error:
        raise SystemExit(str(error)) from error
