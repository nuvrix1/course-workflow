"""Build full-resolution player thumbnails and printable boards from silent clips."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent
MEDIA = SOURCE.parent / "media"
BOARDS = SOURCE.parent / "assets" / "boards"


def draw(key):
    clip = MEDIA / f"{key}.mp4"
    timeline = json.loads((SOURCE / "timings" / f"{key}.json").read_text(encoding="utf-8"))
    first, last = timeline["stages"][0], timeline["stages"][-1]
    # The final equation and diagram have both settled in the last reading pause.
    frames = {"start": first["start_ms"], "end": (last["speech_end_ms"] + last["end_ms"]) // 2}
    if not 0 <= frames["start"] < frames["end"] < timeline["duration_ms"]:
        raise ValueError(f"Invalid poster times for {key}")

    with tempfile.TemporaryDirectory(dir=BOARDS) as work:
        for label, ms in frames.items():
            output = Path(work) / f"{key}-{label}.webp"
            subprocess.run([
                "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1",
                "-ss", f"{ms // 1000}.{ms % 1000:03d}", "-i", str(clip),
                "-map", "0:v:0", "-map_metadata", "-1", "-frames:v", "1",
                "-c:v", "libwebp", "-quality", "92", "-f", "webp", str(output)
            ], check=True)
            if not output.is_file() or not output.stat().st_size:
                raise ValueError(f"Missing {label} frame for {key}")
        for label in frames:
            output = Path(work) / f"{key}-{label}.webp"
            output.replace(BOARDS / output.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("clips", nargs="*", metavar="CLIP", help="e.g. u01-start (default all)")
    keys = cli.parse_args().clips or sorted(p.stem for p in MEDIA.glob("*.mp4"))
    for key in keys:
        if not re.fullmatch(r"u\d{2}(?:-[a-z]+)?", key) or not (MEDIA / f"{key}.mp4").is_file():
            cli.error(f"Unknown clip {key!r}")
    BOARDS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(draw, dict.fromkeys(keys)))


if __name__ == "__main__":
    main()
