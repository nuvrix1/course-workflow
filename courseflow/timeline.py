"""One clock for narration, typed board actions, captions and transcript links."""

import re
from dataclasses import dataclass
from html import escape
from math import ceil

from .common import Problem, require
from .voice import SAMPLES_PER_MS

ACTIONS = ("show", "hide", "trace", "mark", "move", "frame", "focus")
DEFAULT_MS = {
    "show": 400,
    "hide": 320,
    "trace": 1100,
    "mark": 1400,
    "move": 1050,
    "frame": 1450,
    "focus": 1700,
}


def locate(text, anchor):
    """Accept a unique word or phrase, [phrase, occurrence] or a zero-based index."""
    words = text.split()
    if type(anchor) is int:
        require(0 <= anchor < len(words), f"Word index {anchor} is out of bounds")
        return anchor
    n = None
    if isinstance(anchor, list):
        require(
            len(anchor) == 2 and type(anchor[1]) is int and anchor[1] > 0,
            "Expected [phrase, occurrence] with the first occurrence numbered 1",
        )
        anchor, n = anchor
    require(isinstance(anchor, str) and anchor.strip(), "An event needs a spoken trigger")

    def normalize(w):
        return re.sub(r"^\W+|\W+$", "", w.casefold().replace("’", "'"))

    phrase = list(map(normalize, anchor.split()))
    haystack = list(map(normalize, words))
    hits = [i for i in range(len(words)) if haystack[i : i + len(phrase)] == phrase]
    require(hits and (n is None or n <= len(hits)), f"Missing word or phrase {anchor!r}")
    require(n or len(hits) == 1, f"Ambiguous phrase {anchor!r}. Give an occurrence number.")
    return hits[(n or 1) - 1]


def stamp(ms):
    seconds, milli = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}.{milli:03}"


def vtt(captions):
    return "WEBVTT\n\n" + "".join(
        f"{stamp(start)} --> {stamp(end)}\n{escape(text, quote=False)}\n\n"
        for start, end, text in captions
    )


def wrap(words, width=38):
    whole = " ".join(words)
    if len(whole) <= width:
        return whole
    if len(whole) > width * 2 + 1:
        return None
    splits = []
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if max(len(a), len(b)) > width:
            continue
        penalty = 12 if a.split()[-1].lower() in {"a", "an", "the", "of", "to"} else 0
        if a[-1] in ",.!?":
            penalty -= 9
        splits.append((abs(len(a) - len(b)) + penalty, a + "\n" + b))
    return min(splits)[1] if splits else None


def captions_for(text, starts, end, protect, prefer=()):
    """Find readable caption groups. Forced boundaries protect predictions."""
    words = text.split()
    n = len(words)
    best = {n: (0, [])}
    for i in reversed(range(n)):
        for j in range(i + 1, min(n, i + 32) + 1):
            if j - 1 in protect and j - 1 > i:
                break
            if j not in best:
                continue
            printed = wrap(words[i:j])
            if not printed:
                continue
            desired = max(1200, ceil(len(printed) / 0.018))
            stop = starts[j] if j < n else min(end, max(starts[i] + desired, starts[-1] + 740))
            duration = stop - starts[i]
            if duration <= 0:
                continue
            penalty = 2 + abs(duration - 2850) / 1000
            # Prefer starting a thought on the arrival of a visible quantity.
            # Unlike an answer, a routine label can share a caption when
            # splitting would create a flash or an unreadable fragment.
            penalty += sum(min(8, (starts[k] - starts[i]) / 240) for k in prefer if i < k < j)
            penalty += 40 * max(0, desired - duration) / 1000
            penalty += 12 * max(0, duration - 6000) / 1000
            if words[j - 1][-1] in ".,?!":
                penalty -= 1.7
            if j < n and words[j - 1].lower() in {"the", "a", "an", "of", "and", "to"}:
                penalty += 4
            cost = best[j][0] + penalty
            if i not in best or cost < best[i][0]:
                best[i] = cost, [(starts[i], stop, printed), *best[j][1]]
    require(0 in best, "Split long words or rewrite the spoken passage for captions")
    return best[0][1]


@dataclass
class Film:
    timeline: dict
    pcm: bytes
    warnings: list[str]
    audit: list[dict]


def produce(slide, narrator, lexicon):
    """Compose full passages. Silence and timing are always computed together."""
    passages, captions, events, audit, warnings = [], [], [], [], []
    pcm = bytearray()
    elapsed = 0
    visible = set(slide["scene"].get("start", []))
    last_end = {}
    for cue in slide["cues"]:
        label = cue["id"]
        try:
            take = narrator.take(cue, lexicon)
        except Problem as e:
            raise Problem(f"{label} — {e}") from e
        # The decoded consonant usually precedes the graph token boundary
        # by one 25 ms frame. Only the neural clock needs this offset.
        lead = 25 if narrator.voiced else 0
        starts = [elapsed + max(0, t - lead) for t in take.words]
        spoken_end = elapsed + take.duration
        predict = cue.get("predict", False)
        hold = round(1000 * cue.get("hold", 5.2 if predict else 2.5))
        end = spoken_end + hold
        actions, protected, prefer = [], set(), set()
        for event in cue.get("events", []):
            pos = locate(cue["say"], event["at"])
            if event.get("answer"):
                protected.add(pos)
            if any(
                slide["scene"].get("items", {}).get(name, {}).get("type") in ("text", "math")
                for name in event.get("show", [])
            ):
                prefer.add(pos)
            for action in ACTIONS:
                for key in event.get(action, []):
                    item = {
                        "t": starts[pos],
                        "word": pos,
                        "op": action,
                        "id": key,
                        "ms": event.get("ms", DEFAULT_MS[action]),
                    }
                    if action in ("move", "frame"):
                        item["to"] = event[action][key]
                    actions.append(item)
        for item in sorted(actions, key=lambda a: a["t"]):
            key, op, t, ms = (item[k] for k in ("id", "op", "t", "ms"))
            if op in ("show", "trace"):
                require(key not in visible, f"{label} shows visible item {key}")
                visible.add(key)
            else:
                require(key in visible, f"{label} {op} requires visible item {key}")
                if op == "hide":
                    visible.remove(key)
            channel = (key, op if op in ("move", "mark", "frame", "focus") else "opacity")
            require(t >= last_end.get(channel, 0), f"Overlapping actions on {key} in {label}")
            last_end[channel] = t + ms
            events.append(item)
            end = max(end, t + ms + (5000 if predict else 2300))
        subtitles = captions_for(cue["say"], starts, end, protected, prefer)
        if predict:
            # Keep the question visible when the player stops just before the next cue.
            begin, _, line = subtitles[-1]
            subtitles[-1] = (begin, end, line)
        for begin, stop, line in subtitles:
            cps = len(line) * 1000 / (stop - begin)
            if stop - begin < 1200 or cps > 18.01:
                warnings.append(
                    f"{label} at {stamp(begin)} — caption {cps:.1f} chars/s, {stop - begin} ms"
                )
        captions.extend(subtitles)
        words = cue["say"].split()
        wpm = round(len(words) * 60000 / take.duration, 1)
        if wpm > 182 and len(words) >= 9:
            warnings.append(f"{label} — {wpm} words/min. Lower speed or simplify.")
        if take.levels and (take.levels["peak_db"] > -2 or take.levels["lufs"] < -24):
            warnings.append(f"{label} — review the mix {take.levels}")
        passages.append(
            {
                "id": label,
                "label": cue["label"],
                "t": elapsed,
                "end": end,
                "speechEnd": spoken_end,
                "words": starts,
                "say": cue["say"],
                "predict": predict,
            }
        )
        audit.append(
            {
                "id": label,
                "wpm": wpm,
                "quiet_ms": end - spoken_end,
                "levels": take.levels,
                "protected": sorted(protected),
            }
        )
        if narrator.voiced:
            pcm.extend(take.pcm)
            pcm.extend(bytes((end - spoken_end) * SAMPLES_PER_MS * 2))
        elapsed = end
    require(
        not pcm or len(pcm) == elapsed * SAMPLES_PER_MS * 2,
        "The caption clock and the recording have different lengths",
    )
    return Film(
        {"duration": elapsed, "cues": passages, "events": events, "captions": captions},
        bytes(pcm),
        warnings,
        audit,
    )
