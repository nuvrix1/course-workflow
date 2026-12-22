"""Draw a preview of each opening scene and extract the final board from its MP4."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys

from PIL import Image

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE / "boards"))
from board import frame


def posters(item):
    key, film, root = item
    unit, slug = key[1:].split("-", 1)
    opening = frame(unit, dict(film, slug=slug), film["cues"][0], 1)
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-nostdin", "-threads", "1",
        "-sseof", "-0.1", "-i", str(root / "media" / f"{key}.mp4"),
        "-map", "0:v:0", "-frames:v", "1", "-threads", "1", "-c:v", "png",
        "-f", "image2pipe", "pipe:1",
    ])
    ending = Image.open(BytesIO(raw))
    for suffix, image in (("start", opening), ("end", ending)):
        if image.size != (960, 720):
            raise ValueError(f"Unexpected {suffix} poster size for {key}")
        path = root / "assets" / "boards" / f"{key}-{suffix}.webp"
        image.convert("RGB").save(path, "WEBP", quality=93)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="*", help="Clip names in films.json, e.g. u03-tree")
    parser.add_argument("--output", type=Path, default=SOURCE.parent,
                        help="Course root containing the rendered media directory")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    films = json.loads((SOURCE / "films.json").read_text(encoding="utf-8"))
    keys = args.clips or sorted(films)
    for key in keys:
        if key not in films or not re.fullmatch(r"u\d\d-[a-z0-9-]+", key):
            parser.error(f"Unknown clip {key}")
    root = args.output.resolve()
    (root / "assets" / "boards").mkdir(parents=True, exist_ok=True)
    tasks = [(k, films[k], root) for k in dict.fromkeys(keys)]
    if args.jobs == 1:
        for task in tasks:
            posters(task)
    else:
        with ProcessPoolExecutor(max_workers=min(args.jobs, len(tasks))) as pool:
            list(pool.map(posters, tasks))


if __name__ == "__main__":
    main()
