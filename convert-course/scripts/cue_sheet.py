"""Print a teaching timeline from local WebVTT and optional board cues."""

import argparse
import json
import math
import re
from functools import lru_cache
from pathlib import Path


def timestamp_ms(value):
    fields = re.fullmatch(r"(?:(\d{2,}):)?([0-5]\d):([0-5]\d)\.(\d{3})", value)
    if not fields:
        raise ValueError(f"Invalid WebVTT timestamp {value!r}")
    h, m, s, ms = map(int, fields.groups("0"))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def captions(text):
    text = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n(?:[ \t]*\n)+", text.strip())
    if not re.match(r"WEBVTT(?:\s|$)", blocks[0]) or "-->" in blocks[0]:
        raise ValueError("Expected a WEBVTT header")
    for block in blocks[1:]:
        if re.match(r"(?:NOTE|STYLE|REGION)(?:\s|$)", block):
            continue
        lines = block.splitlines()
        i = 0 if "-->" in lines[0] else 1  # Optional cue identifier
        if len(lines) <= i or "-->" not in lines[i]:
            raise ValueError(f"Missing cue times near {lines[0]!r}")
        left, right = lines[i].split("-->", 1)
        start = timestamp_ms(left.strip())
        end = timestamp_ms(right.split(maxsplit=1)[0] if right.strip() else "")
        if end <= start:
            raise ValueError(f"Invalid cue interval {lines[i]}")
        words = " ".join(" ".join(lines[i + 1:]).split())
        if words:
            yield start, end, words


def passage_description(cues, index):
    """Describe the planned layout without guessing the renderer's choice of motion."""
    cue = cues[index]
    keep = cue.get("retain", 0)
    parts = [cue["label"]]
    if keep:
        if keep not in (1, 2) or keep > index or (keep == 2 and not cues[index - 1].get("retain")):
            raise ValueError(f'Unavailable prior equation in {cue["label"]}')
        parts.extend(f'keep {prior["board"]}' for prior in cues[index - keep:index])
        parts.append(f'add {cue["board"]}')
    elif cue.get("slide_pair"):
        parts.append(f'pair within cue {cue["board"]}')
    else:
        parts.append(f'final board {cue["board"]}')
    return " | ".join(parts)


def board_events(lesson, stages, subtitles, min_lead=None):
    """Pair words by position, including repeated words. Times describe the saved schedule."""
    script = [line.split() for cue in lesson["cues"] for line in cue["lines"]]
    tokens = [word for line in script for word in line]
    if tokens != [word for _, _, words in subtitles for word in words.split()]:
        raise ValueError("Caption text differs from the script. Check the recording and rebuild.")
    caption_at = [caption for caption in subtitles for _ in caption[2].split()]
    position = 0
    for index, (cue, stage) in enumerate(zip(lesson["cues"], stages, strict=True)):
        start, end = stage["start_ms"], stage["end_ms"]
        if not 0 <= start <= stage["speech_end_ms"] <= end:
            raise ValueError(f'Invalid hold in {cue["label"]}')
        if min_lead is None:
            yield start, end, "passage", passage_description(lesson["cues"], index)
        starts = []
        onsets = stage.get("word_starts_ms")
        if min_lead is not None and onsets is None:
            raise ValueError("Lead review needs word timing data")
        if onsets is not None and len(onsets) != len(cue["lines"]):
            raise ValueError("Wrong number of word timing groups")
        if not len(stage["line_starts_ms"]) == len(stage["line_ends_ms"]) == len(cue["lines"]):
            raise ValueError("Wrong number of phrase intervals")
        previous = start
        for i, phrase in enumerate(cue["lines"]):
            begin, finish = stage["line_starts_ms"][i], stage["line_ends_ms"][i]
            if not previous <= begin <= finish <= stage["speech_end_ms"]:
                raise ValueError("Invalid phrase interval")
            previous = finish
            starts.append(position)
            length = len(phrase.split())
            if onsets is not None and len(onsets[i]) != length:
                raise ValueError(f'Word count differs in {cue["label"]}')
            if onsets is not None and (onsets[i] != sorted(onsets[i])
                                       or any(not begin <= t <= finish for t in onsets[i])):
                raise ValueError("Invalid word onset")
            position += length
        lines = cue["board_parts"] if "board_parts" in cue else [cue["board_line"]]
        offsets = cue.get("board_words", [0] * len(lines))
        steps = zip(lines, offsets, stage["board_ms"], strict=True)
        for n, (line, word, reveal) in enumerate(steps, 1):
            if not (0 <= line < len(starts) and 0 <= word < len(cue["lines"][line].split())
                    and start <= reveal < end):
                raise ValueError(f'Invalid reveal in {cue["label"]}')
            step = f"{n}/{len(lines)}"
            if onsets is None:
                yield reveal, None, "reveal", f"{step} in phrase {line + 1} (no word timing)"
                continue
            token = starts[line] + word
            onset = onsets[line][word]
            first, _, caption = caption_at[token]
            lead = (reveal - first) / 1000
            detail = f'{step} on “{tokens[token]}” at {onset/1000:.3f}s | caption lead {lead:.3f}s'
            if min_lead is None:
                for number, offset, *_ in cue.get("term_links", []):
                    if number == n:
                        if not -cue.get("retain", 0) <= offset < 0:
                            raise ValueError(f'Unavailable term source in {cue["label"]}')
                        detail += f' | match term from “{lesson["cues"][index + offset]["label"]}”'
                yield reveal, None, "reveal", detail
            elif n > 1 and lead >= min_lead:
                yield reveal, None, "reveal", f'{cue["label"]} | {detail} | {caption}'
        if min_lead is not None:
            continue
        if onsets is not None:
            for name, (line, word, seconds) in cue.get("mark_words", {}).items():
                if not (0 <= line < len(starts) and 0 <= word < len(onsets[line])):
                    raise ValueError(f'Invalid mark trigger in {cue["label"]}')
                trigger = tokens[starts[line] + word]
                yield onsets[line][word], None, "mark", f'{name} on “{trigger}” for {seconds:g}s'
        for when in stage.get("diagram_ms", []):
            yield when, None, "diagram", "cut"
        gaps = zip(stage["line_ends_ms"][:-1], stage["line_starts_ms"][1:], strict=True)
        for stop, following in gaps:
            if following - stop >= 1000:
                yield stop, following, "gap", f"{(following-stop)/1000:.3f}s between phrases"
        last = stage["speech_end_ms"]
        yield last, end, "hold", f"{(end-last)/1000:.3f}s after speech"


@lru_cache(maxsize=1)
def films(catalog):
    return json.loads(catalog.read_text(encoding="utf-8"))


def timeline(path, *, catalog=None, min_lead=None):
    subtitles = list(captions(path.read_text(encoding="utf-8-sig")))
    if not subtitles:
        raise ValueError("No nonempty captions")
    events = [(a, b, "caption", text) for a, b, text in subtitles] if min_lead is None else []
    if catalog is not None:
        timing = path.with_suffix(".timing.json")
        if timing.is_symlink():
            raise ValueError("Expected a regular timing file")
        lesson = films(catalog)[path.stem]
        stages = json.loads(timing.read_text(encoding="utf-8"))["stages"]
        events.extend(board_events(lesson, stages, subtitles, min_lead))
    elif min_lead is not None:
        raise ValueError("Lead review needs --catalog and word timing data")
    return sorted(events, key=lambda event: event[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vtt", type=Path, nargs="+", help="Local WebVTT files")
    parser.add_argument("--start", type=float, default=0, help="Start time in seconds")
    parser.add_argument("--end", type=float, help="Stop before this time in seconds")
    parser.add_argument("--catalog", type=Path,
                        help="Include board events from this JSON catalog and sibling timing files")
    parser.add_argument("--min-lead", type=float, metavar="SECONDS",
                      help="Only list second and later board steps whose captions start at least "
                           "this far before the reveal (word timings required)")
    args = parser.parse_args()
    if not (math.isfinite(args.start) and args.start >= 0) or (
        args.end is not None and not (math.isfinite(args.end) and args.end > args.start)
    ):
        parser.error("Choose a nonnegative start and a later end")
    if args.min_lead is not None and not (math.isfinite(args.min_lead) and args.min_lead >= 0):
        parser.error("Choose a finite, nonnegative caption lead")
    for path in args.vtt:
        try:
            events = timeline(path, catalog=args.catalog, min_lead=args.min_lead)
        except (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError) as exc:
            parser.error(f"Cannot read {path} or its timing data ({exc})")
        for start, end, kind, text in events:
            if args.end is not None and start / 1000 >= args.end:
                break
            if start / 1000 < args.start and (end is None or end / 1000 <= args.start):
                continue
            span = f"{start/1000:.3f}" + (f"–{end/1000:.3f}" if end is not None else "")
            prefix = f"{path} " if len(args.vtt) > 1 else ""
            print(f"{prefix}{span:>19}  {kind:<8} {text}")


if __name__ == "__main__":
    main()
