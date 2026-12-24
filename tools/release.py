"""Create or verify the toolkit and reviewed courses from explicit paths. Never publishes."""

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

# Each pin covers every relative filename and its SHA-256 in one independent edition.
EDITIONS = {
    "examples/ece210/": "0e110e121bf2c7de45d6bbf2c210f70f6db2e5fc0e1adafeeebae19edbb826ca",
    "examples/ece313/": "8d4b521d6ea331e28f911a71642c6879209ff6087bc9fa41e19d4562ae8fa0bc",
}
# Keep README captures outside both the course editions and the Pages inputs.
PREVIEWS = "docs/previews/"
PINNED_TREES = {
    **EDITIONS,
    PREVIEWS: "3e529becf75eb4b2a999712b8c54ea259c07b36ab07d80e6c832d0c85b1395da",
}
PINNED_FILES = {
    "pages/social-preview.png": "6f2ef6cfbf2700db59f61c06b85825e05be196e02eae1dac590e33161ea9a4c1",
    "pages/previews/ece210.png": "97ecd12981ea47fc6d6bef68980af1f4369f6062688551aa0af655bfbf5f259b",
    "pages/previews/pilots-ece210.png": "086ff7778f7017d9c4ce69af3c876cdd6b22bfb33ac6e09ae5390006a914cb67",
    "pages/previews/ece313.png": "76c1b1d0de2f6dfc6c159d68501be79bd687c7a2db490a91abed804068ddadb5",
    "pages/previews/pilots-ece313.png": "3c65d27a4e6cc0109168a114e19f541cbf7c8b2e2137484af59b88730d4435ea",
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
    """High-signal checks only. A human must still review content and rights."""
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
        preview = name.startswith(PREVIEWS) and source.suffix == ".webp"
        if not (course_asset or preview or name in PINNED_FILES):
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
        "--source-zip", type=Path, help="Create a new source archive outside the tree"
    )
    group.add_argument(
        "--verify", type=Path, help="Compare a source archive with the current allowlist"
    )
    parser.add_argument(
        "--strict", action="store_true", help="Reject unexpected local files as well"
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
