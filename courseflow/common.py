"""Small deterministic building blocks shared by the authoring commands."""

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
EXAMPLES = PACKAGE / "examples"
WEB = PACKAGE / "web"
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
RESERVED = re.compile(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])", re.IGNORECASE)


class Problem(ValueError):
    """A project or command-line error with an actionable explanation."""


def require(condition, message):
    if not condition:
        raise Problem(message)


def slug(value, where="ID"):
    require(
        isinstance(value, str)
        and len(value) <= 64
        and SLUG.fullmatch(value)
        and not RESERVED.fullmatch(value),
        f"{where} needs a portable lowercase ID such as wave-speed",
    )
    return value


def plain(value, where="text"):
    require(
        isinstance(value, str)
        and value.strip()
        and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]", value),
        f"Expected nonempty, printable {where}",
    )
    return value


def serial(value, *, pretty=False):
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
        separators=None if pretty else (",", ":"),
        indent=2 if pretty else None,
    )


def digest(data):
    if not isinstance(data, bytes):
        data = serial(data).encode()
    return hashlib.sha256(data).hexdigest()


def scene_for_digest(scene):
    """Keep SVG paint order when digest sorts object keys."""
    if not scene or len(scene["items"]) == 1:
        return scene
    return {**scene, "items": list(scene["items"].items())}


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def pairs(items):
    obj = {}
    for key, val in items:
        require(key not in obj, f"Duplicate JSON key {key!r}")
        obj[key] = val
    return obj


def invalid(value):
    raise Problem(f"Invalid number {value}")


def load(path):
    try:
        return json.loads(
            path.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs, parse_constant=invalid
        )
    except (ValueError, OSError, RecursionError) as e:
        raise Problem(f"Check {path.name} ({e})") from e


def save(path, data):
    """Write only changed bytes, with no partial file visible to the next reader."""
    if not isinstance(data, bytes):
        data = data.encode("utf-8")
    require(not path.is_symlink(), f"Refusing to replace a link at {path.name}")
    if path.is_file() and path.stat().st_size == len(data) and file_hash(path) == digest(data):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return True


def write_json(path, obj):
    return save(path, serial(obj, pretty=True) + "\n")


def inside(root, relative):
    """Resolve an existing ordinary file without following links, including ancestors."""
    path = Path(relative)
    require(
        not path.is_absolute()
        and path.parts
        and ".." not in path.parts
        and not path.drive
        and "\\" not in str(relative),
        "Expected a local relative file",
    )
    target = root
    for name in path.parts:
        target = target / name
        require(not target.is_symlink(), f"Symlinks are not inputs ({name})")
    require(target.is_file(), f"Missing input {path.as_posix()}")
    return target


def separate(*paths):
    roots = [Path(p).resolve() for p in paths if p is not None]
    for i, root in enumerate(roots):
        for other in roots[:i]:
            require(
                not (root.is_relative_to(other) or other.is_relative_to(root)),
                f"Keep these directories separate — {root} and {other}",
            )


def license_text():
    source = PACKAGE.parent / "LICENSE"
    if (
        source.is_file()
        and not source.is_symlink()
        and (PACKAGE.parent / "convert-course").is_dir()
    ):
        return source.read_bytes()
    from importlib.metadata import distribution

    metadata = distribution("courseflow-local")
    path = next(p for p in metadata.files if str(p).endswith(".dist-info/licenses/LICENSE"))
    return metadata.locate_file(path).read_bytes()
