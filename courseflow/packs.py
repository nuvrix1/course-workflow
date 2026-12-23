"""Local transport for approved synthetic takes, separate from source and site."""

import json
import re
from contextlib import nullcontext
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from zipfile import BadZipFile, ZipFile

from .assets import typeface
from .common import Problem, digest, inside, license_text, load, pairs, plain, require, save
from .output import archive
from .voice import Take, valid_take, wav

CHECKSUM = re.compile("[a-f0-9]{64}")
MEMBER = re.compile(r"speech/([a-f0-9]{64})\.(?:json|wav)")
FONT_FILES = {
    "assets/nunito.woff2": "ba344451eab25b217a165363b1982048a5e5830a0daf36577973955a04cac793",
    "assets/OFL.txt": "40991bfa02ac620aae16dc527f3c47765a25e43f270d4c301ee6ab663a8d9015",
}
# Preserve the original demo pack byte for byte. An edited notice uses the new format.
DEMO_NOTICE = (
    "The original Lantern Basin text, illustrations and synthetic readings are offered under "
    "the MIT License in LICENSE.txt to the extent rights apply. Third-party resources keep "
    "their own terms."
)


def notices(content_notice=None):
    if content_notice is None or content_notice == DEMO_NOTICE:
        terms = (
            b"The original Course Workflow example readings are offered under the MIT License "
            b"in LICENSE.txt to the extent rights apply. Other authors retain rights to their "
            b"own readings. Check the course credits for terms before sharing."
        )
    else:
        # Only the public course notice may accompany the fixed toolkit and model credits.
        plain(content_notice, "course contentNotice")
        require(
            not re.search(
                r"(?i)(?:file://|(?:^|[\s(])(?:[a-z]:[\\/]|(?:~|\.{1,2})?[/\\]\S)|"
                r"https?://[^\s/]+:[^\s/]+@|[\u202a-\u202e\u2066-\u2069])",
                unquote(content_notice),
            ),
            "Remove private paths, credentials or hidden formatting from contentNotice",
        )
        terms = content_notice.encode("utf-8")
    credits = (
        terms + b"\n\nNarration uses Kokoro-82M v1.0 (hexgrad, ONNX Community, Apache-2.0). "
        b"See https://huggingface.co/hexgrad/Kokoro-82M for the original model card "
        b"and credits. No model or training audio is included.\n"
    )
    require(len(credits) < 200_000, "Shorten contentNotice for the readings pack")
    return {
        "LICENSE.txt": license_text(),
        "CREDITS.txt": credits,
    }


def check_notices(actual, content_notice):
    # Legacy packs may omit both notices or include the original fixed pair.
    require(
        not actual or actual == notices() or actual == notices(content_notice),
        "Check the readings notices against contentNotice in course.json",
    )


def check_extracted_notices(folder, content_notice):
    actual = {}
    for name in notices():
        path = folder / name
        if path.exists() or path.is_symlink():
            path = inside(folder, name)
            require(path.stat().st_size < 200_000, "Oversized readings notices")
            actual[name] = path.read_bytes()
    check_notices(actual, content_notice)


def validate(key, info, data):
    require(
        isinstance(info, dict) and set(info) == {"words", "duration", "levels", "sha256", "timing"},
        "Unexpected metadata in speech pack",
    )
    levels = info["levels"]
    require(
        isinstance(levels, dict)
        and set(levels) == {"lufs", "peak_db"}
        and all(type(v) in (int, float) and isfinite(v) for v in levels.values()),
        "Invalid take measurements",
    )
    require(
        isinstance(info["words"], list) and 1 <= len(info["words"]) <= 85,
        "Invalid take alignment length",
    )
    take = Take(info["words"], info["duration"], data[44:], levels)
    require(
        data == wav(take.pcm)
        and info["sha256"] == digest(data)
        and valid_take(take, len(take.words))
        and info["timing"] == digest([key, take.words, take.duration, levels, info["sha256"]]),
        f"Check the reading {key}",
    )
    return take


def export(cache, output, font=None):
    report = load(inside(cache, "report.json"))
    keys = report.get("takes")
    require(
        keys and all(isinstance(k, str) and CHECKSUM.fullmatch(k) for k in keys),
        "Build synthetic speech before exporting readings",
    )
    require(
        not output.resolve().is_relative_to(cache.resolve()), "Export outside the private cache"
    )
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        for name, data in notices(report.get("contentNotice")).items():
            save(folder / name, data)
        for key in sorted(set(keys)):
            audio = inside(cache, f"speech/{key}.wav").read_bytes()
            info = load(inside(cache, f"speech/{key}.json"))
            validate(key, info, audio)
            save(folder / f"speech/{key}.wav", audio)
            # Re-serialize a closed set of fields. Drop private filenames and metadata.
            save(
                folder / f"speech/{key}.json",
                json.dumps(info, sort_keys=True, separators=(",", ":")) + "\n",
            )
        if font:
            for name, data in typeface(font).items():
                save(folder / name, data)
        archive(
            folder,
            [p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()],
            output,
        )
    return {"archive": str(output), "takes": len(keys)}


def open_pack(path, content_notice=None):
    try:
        with ZipFile(path) as bundle:
            seen = set()
            terms = notices()
            for info in bundle.infolist():
                name = info.filename
                require(
                    (MEMBER.fullmatch(name) or name in FONT_FILES or name in terms)
                    and name not in seen
                    and info.file_size < (6_000_000 if name.endswith(".wav") else 200_000),
                    "Unexpected speech pack member",
                )
                seen.add(name)
            actual = {name: bundle.read(name) for name in terms if name in seen}
            check_notices(actual, content_notice)
            keys = {MEMBER.fullmatch(s)[1] for s in seen if s.endswith(".wav")}
            require(
                keys and len(seen - set(FONT_FILES) - set(terms)) == len(keys) * 2,
                "Incomplete speech pack",
            )
            require(
                {f"speech/{k}.json" for k in keys} == {p for p in seen if p.endswith(".json")},
                "Mismatched speech pack keys",
            )
            font = {}
            if set(FONT_FILES) & seen:
                for name, expected in FONT_FILES.items():
                    require(name in seen, "Missing font or license")
                    font[name] = bundle.read(name)
                    require(digest(font[name]) == expected, "Font or license changed")
            return font
    except (BadZipFile, OSError, RuntimeError) as e:
        raise Problem("Supply a valid local take pack") from e


def reading(path, key):
    try:
        with nullcontext(path) if isinstance(path, ZipFile) else ZipFile(path) as bundle:
            raw = bundle.read(f"speech/{key}.json")
            data = bundle.read(f"speech/{key}.wav")
        return validate(key, json.loads(raw, object_pairs_hook=pairs), data)
    except (BadZipFile, KeyError, ValueError, OSError) as e:
        raise Problem(f"Check the take pack or rebuild changed speech with --voice ({key})") from e
