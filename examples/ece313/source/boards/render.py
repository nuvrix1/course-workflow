"""Draw silent probability lessons and generate captions from the same text clock."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import tempfile

from captions import blocks
from motion import FPS, Stage

SOURCE = Path(__file__).resolve().parents[1]
ROOT = SOURCE.parent


def clock(cue, first_frame, stretch):
    """Space each word by length and leave room after punctuation."""
    start = first_frame / FPS
    moment = round(start * 1000) + round(550 * stretch)
    times = []
    for word in cue["say"].split():
        times.append(moment / 1000)
        gap = 210 if word[-1] in ".!?" else 114 if word[-1] in ",:;" else 0
        moment += round(stretch * (225 + 36 * len(word) + gap))
    end = (moment + 340) / 1000
    return dict(start=start, reading_end=end, words=times,
                end=round((end + cue["pause"]) * FPS) / FPS)


def timeline(key, film):
    unit, slug = key[1:].split("-", 1)
    source = dict(film, slug=slug)
    stages = []
    captions = ["WEBVTT\n\n"]
    first = 0
    for index, cue in enumerate(film["cues"]):
        # Some gestures and equation changes need longer than a normal reading.
        # Stretch only this passage when a fixed-duration reveal would collide.
        for factor in (1, 1.12, 1.25, 1.5, 1.8, 2.1):
            row = clock(cue, first, factor)
            try:
                stage = Stage(unit, source, index, row, stages[-1] if stages else None)
                caption = blocks(cue, stage.row)
                stage.frames()
                break
            except (ValueError, AssertionError) as error:
                if factor == 2.1:
                    error.add_note(f"Check {key} cue {index + 1}")
                    raise
        first = stage.end
        stages.append(stage)
        captions.append(caption)
    timing = {"duration_ms": first * 1000 // FPS, "stages": [
        {"start_ms": s.start * 1000 // FPS, "end_ms": s.end * 1000 // FPS,
         "reading_end_ms": round(s.row["reading_end"] * 1000)} for s in stages]}
    return stages, timing, "".join(captions).rstrip() + "\n"


def encode(stages, out):
    frames = []
    for stage in stages:
        for at, image in stage.changes():
            name = f"f{len(frames)}.png"
            image.save(out / name, compress_level=1)
            frames.append((at, name))
    frames.append((stages[-1].end - 1, frames[-1][1]))
    # Long stills receive one packet per second for reliable browser seeking.
    # Short transitions keep the exact 50 ms spacing of the board clock.
    samples = []
    for (at, name), (later, _) in zip(frames, frames[1:]):
        samples.extend((t, name) for t in range(at, later, FPS))
    frames = samples + frames[-1:]
    lines = [f"file '{name}'\noption framerate {FPS}\nduration {(later - at)/FPS:.3f}\n"
             for (at, name), (later, _) in zip(frames, frames[1:])]
    lines.append(f"file '{frames[-1][1]}'\noption framerate {FPS}\n")
    (out / "frames.txt").write_text("".join(lines), encoding="ascii")
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-filter_threads", "1",
        "-threads", "1", "-f", "concat", "-safe", "0", "-i", "frames.txt",
        "-map", "0:v:0", "-an", "-sn", "-dn", "-map_metadata", "-1", "-map_chapters", "-1",
        "-vf", "format=yuv420p", "-fps_mode", "vfr", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-preset", "superfast", "-threads", "2", "-crf", "17",
        "-tune", "stillimage", "-movflags", "+faststart",
        "-bf", "0", "-frames:v", str(len(frames)), "video.mp4"
    ], cwd=out, check=True)


def build(item):
    key, film, output, text_only = item
    media = output / "media"
    stages, timing, captions = timeline(key, film)
    with tempfile.TemporaryDirectory(dir=media) as tmp:
        work = Path(tmp)
        if not text_only:
            encode(stages, work)
            (work / "video.mp4").replace(media / f"{key}.mp4")
        (work / "captions.vtt").write_text(captions, encoding="utf-8")
        (work / "captions.vtt").replace(media / f"{key}.vtt")
        (work / "clock.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
        (work / "clock.json").replace(output / "source" / "timings" / f"{key}.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="*", help="Clip names in films.json, e.g. u03-tree")
    parser.add_argument("--output", type=Path, default=ROOT, help="Destination course directory")
    parser.add_argument("--jobs", type=int, default=1, help="Parallel renders")
    parser.add_argument("--text-only", action="store_true", help="Only write captions and timing files")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    films = json.loads((SOURCE / "films.json").read_text(encoding="utf-8"))
    selected = args.clips or sorted(films, key=lambda k: -len(films[k]["cues"]))
    for key in selected:
        if key not in films or not re.fullmatch(r"u\d\d-[a-z0-9-]+", key):
            parser.error(f"Unknown clip {key}")
    output = args.output.resolve()
    (output / "media").mkdir(parents=True, exist_ok=True)
    (output / "source" / "timings").mkdir(parents=True, exist_ok=True)
    tasks = [(k, films[k], output, args.text_only) for k in dict.fromkeys(selected)]
    if args.jobs == 1:
        for task in tasks:
            build(task)
    else:
        with ProcessPoolExecutor(max_workers=min(args.jobs, len(tasks))) as pool:
            list(pool.map(build, tasks))


if __name__ == "__main__":
    main()
