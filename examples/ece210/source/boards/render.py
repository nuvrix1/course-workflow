"""Render silent teaching boards and timed captions from the course source."""

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parent.parent
MEDIA = SOURCE.parent / "media"
FPS = 25


def ffmpeg(work, *args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *args],
        check=True, cwd=work,
    )


def timestamp(milliseconds):
    seconds, millis = divmod(milliseconds, 1000)
    minutes, second = divmod(seconds, 60)
    hours, minute = divmod(minutes, 60)
    return f"{hours:02}:{minute:02}:{second:02}.{millis:03}"


NUMBERS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen
             fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty
             seventy eighty ninety hundred thousand point half quarter thirds quarters tenth tenths
             eighth eighths third sixth""".split())
UNITS = set("""volt volts watt watts ohm ohms kilohm kilohms amp amps ampere amperes milliamp
            milliamps milliwatt milliwatts hertz kilohertz radian radians degree degrees second
            seconds millisecond milliseconds percent squared microfarad microfarads farad farads
            henry henries millihenry millihenries cycle cycles joule joules""".split())
CONNECTORS = set("""a an the of in to by and or at each its with that this from through into between
                 as is are over times minus plus divided greater less equal which have we our so
                 for their an your""".split())


# Prefer a break before a technical term to splitting the name over two lines.
TERMS = {"thévenin", "op", "ideal", "internal", "angular", "negative", "positive",
         "imaginary", "real", "fundamental", "plus", "minus", "input", "output",
         "impulse", "root", "square", "sampling", "feedback", "cosine", "sine"}
TERM_PAIRS = {tuple(pair.split()) for pair in """
voltage follower, voltage divider, open circuit, time constant, series resistance, load resistance,
meter needs, current source, power supplies, current rule, voltage rule, fourier transform,
fourier series, voltage amplitude, source voltage, load voltage, load current, load power,
initial voltage, initial current, dependent source, resistor current, time delay, frequency response,
angular frequency, frequency omega, voltage source, unit step, step response, divided by,
open port, negative feedback, root mean, mean square, complex conjugate, omega naught,
operational amplifier, input resistance, peak current, peak voltage, source resistance, voltage drop,
capacitor voltage, inductor current, terminal voltage, controlled source, independent voltage,
independent current, node voltage, voltage gain, carrier frequency, cutoff frequency, corner frequency,
transfer function, unit impulse, absolute value, sampling rate, sampling frequency, capacitive reactance,
inductive reactance, inverse tangent, phase shift, closed loop, open loop, low pass, high pass,
upper limit, lower limit, left sided, right sided, laplace transform, squared magnitude,
reactive power, average power, power factor, current limit, time domain, frequency domain,
impulse response, phase angle, frequency axis, time axis, linear range, delta tau,
input signal, phase slope, time invariance, steady state, time invariant, sine wave, cosine wave,
angular speed, half cycle, unilateral transform, bilateral transform, sign convention,
test source, potential difference, current phasor, voltage phasor, frequency band,
open terminals, feedback path, square wave, pass band, low frequency, high frequency,
power supply, minus input, plus input, first harmonic, second harmonic, third harmonic,
common period, initial value, final value, upper edge, lower edge, sensor voltage, output voltage,
load impedance, source impedance, output current, extra current, left edge, right edge,
two pi, angular velocity, number one, summing junction, too low, too high, too small, too large,
j omega, b sub, h evaluated, per second, all time, current one, current two
""".split(",")}
RESULT_WORDS = {"so", "gives", "equals", "or", "which", "plus", "and", "then",
                "giving", "is", "about", "implies", "leaving", "for"}


def caption_pages(line, word_ms, reveals=()):
    """Break at a phrase, keeping quantities together on two short lines."""
    words = line.split()
    n = len(words)
    if (not n or len(word_ms) != n+1 or word_ms[0] < 0
            or any(a>b for a,b in zip(word_ms,word_ms[1:]))
            or any(type(i) is not int or not 0 <= i < n for i in reveals)):
        raise ValueError(f"Bad word timings for {line}")

    def boundary(i):
        if i == n:
            return 0
        prev, following = words[i-1].lower(), words[i].lower().rstrip(".,?!")
        # Give a question its own caption when the next sentence fits.
        if prev.endswith("?"):
            return -30
        if prev.endswith("."):
            return -10
        if prev.endswith(","):
            return -3
        if all(part in NUMBERS for part in prev.split("-")) and following in NUMBERS | UNITS:
            return 120
        if prev in {"minus","plus","negative","positive"} and following in NUMBERS:
            return 70
        if ((prev,following) in {("half","an"), ("upper","frequency"), ("lower","frequency")}
                or prev == "rms" and following in {"current","voltage","meter","value"}):
            return 32
        if prev in TERMS or (prev, following) in TERM_PAIRS:
            return 22
        if prev in CONNECTORS or following == "than":
            return 18
        if ((len(prev) == 1 and following in {"of","to","sub","theta"})
                or prev in {"sub","delta","j","per"}):
            return 16
        if prev in {"greater","less","than","e","equals","over","across","has","must",
                    "will","was","can","let","now","whose","where","but","he","is","little","also"}:
            return 3
        if following in {"when","so","then","but","since","because","if","and","or","with","while","as","which"}:
            return -1
        return 0

    # Minimize the total cost of splitting a line into caption pages.
    breaks = [0] + [boundary(i) for i in range(1,n+1)]
    best = {n: (0, [])}
    for i in reversed(range(n)):
        candidates = []
        for j in range(i+1, n+1):
            phrase = " ".join(words[i:j])
            if len(phrase) > 77:
                break
            if j not in best or word_ms[j] <= word_ms[i]:
                continue
            wrap_cost = 0
            if len(phrase) > 38:
                wraps = []
                for k in range(i+1, j):
                    left, right = " ".join(words[i:k]), " ".join(words[k:j])
                    if max(len(left), len(right)) <= 38:
                        balance = abs(len(left)-len(right))/6
                        if min(k-i, j-k) == 1:
                            balance += 16
                        if min(len(left),len(right)) < 11:
                            balance += 4
                        wraps.append((balance + max(-3, breaks[k]), left+"\n"+right))
                if not wraps:
                    continue
                wrap_cost, phrase = min(wraps)
            seconds = (word_ms[j]-word_ms[i])/1000
            # Avoid showing a result several seconds before it appears on
            # the board. A short result still needs enough time to be read.
            preview = sum(3*max(0, (word_ms[p]-word_ms[i])/1000-.85)
                          for p in reveals if i < p < j)
            # Allow a separate caption for an answer such as "or three
            # volts". Very short answers read better with the calculation.
            result = (i in reveals and i > 0 and words[i].lower() in RESULT_WORDS
                      and seconds >= 1.4)
            cost = ((0 if result else 5) + (seconds-3)**2 + 100*max(0, 1.65-seconds)**2
                    + 4*max(0, len(phrase)/seconds-17.5)**2 + breaks[j] + wrap_cost/2 + preview)
            rest, tail = best[j]
            candidates.append((cost+rest, [(word_ms[i], word_ms[j], phrase), *tail]))
        if candidates:
            best[i] = min(candidates)
    if 0 not in best:
        raise ValueError(f"Cannot fit caption: {line}")
    # Keep the first and last word anchored to the phrase. Within a
    # phrase, lend a fast caption up to 200 ms from a slower adjacent one.
    pages = best[0][1]
    for i in range(len(pages)-1):
        first, split, before = pages[i]
        _, last, after = pages[i+1]
        low = first + max(1350, math.ceil(1000*len(before)/18))
        high = last - max(1350, math.ceil(1000*len(after)/18))
        if (low > high and last-first >= 2700
                and max(len(before)/(split-first), len(after)/(last-split)) > .019):
            # Balance unusually fast captions. Otherwise prefer the word onset.
            ideal = first + round((last-first)*len(before)/(len(before)+len(after)))
            low = high = min(last-1350, max(first+1350, ideal))
        if low <= high:
            target = max(low, min(split, high))
            adjusted = max(split-200, min(split+200, target))
            pages[i] = first, adjusted, before
            pages[i+1] = adjusted, last, after
    return pages


def result_captions(line, starts, finish, following, reveals):
    """Use a little of the gap after a short answer to avoid previewing it."""
    pages = caption_pages(line, [*starts, finish], reveals)
    if not reveals or not reveals[-1]:
        return pages
    index = reveals[-1]
    result = line.split()[index:]
    if len(result) > 5 or result[0].lower() not in {"or", "equals", "gives", "giving", "leaving", "which", "so", "about"}:
        return pages
    first = starts[index]
    if first - pages[-1][0] < 950 or finish-first >= 1650:
        return pages
    # Leave at least 200 ms clear before the next phrase. Keep the start
    # of the answer anchored to the word that triggers the board change.
    last = min(first + 1650, finish + 650, following - 200)
    if last <= finish or last - first < 1400:
        return pages
    trial = caption_pages(line, [*starts, last], reveals)
    if trial[-1][0] != first or any(b-a < 1350 or len(txt)*1000 > 19*(b-a) for a,b,txt in trial):
        return pages
    return trial


def timed_captions(lesson, stages):
    """Use word timings and the board schedule for the same clip."""
    captions = ["WEBVTT", ""]
    for cue, stage in zip(lesson["cues"], stages, strict=True):
        rows = cue.get("board_parts") or [cue.get("board_line")]
        offsets = cue.get("board_words", [0]*len(rows))
        phrases = zip(cue["lines"], stage["word_starts_ms"], stage["line_ends_ms"], strict=True)
        for i, (line, starts, finish) in enumerate(phrases):
            reveals = [word for row, word in zip(rows, offsets, strict=True) if row == i]
            if i+1 < len(cue["lines"]):
                following = stage["word_starts_ms"][i+1][0]
            else:
                following = stage["end_ms"]
            for first, last, page in result_captions(line, starts, finish, following, reveals):
                captions.extend([f"{timestamp(first)} --> {timestamp(last)}", page, ""])
    return "\n".join(captions)


def stage_frames(cue, timing, onsets):
    """Schedule drawings independently of equations. Unspecified drawings stay still."""
    count = len(onsets)
    start = timing["start_ms"] * FPS // 1000
    if not count or count != len(timing["line_ends_ms"]):
        raise ValueError(f"Missing line timings for {cue['label']}")

    def word_frame(line, word):
        if (type(line) is not int or type(word) is not int or not 0 <= line < count
                or not 0 <= word < len(onsets[line])):
            raise ValueError(f"Unknown word ({line}, {word}) in {cue['label']}")
        first = onsets[line][word]
        frame = math.ceil(first * FPS / 1000)
        if first < timing["start_ms"] or frame * 1000 >= timing["line_ends_ms"][line] * FPS:
            raise ValueError(f"Word outside its time slot in {cue['label']}")
        return frame

    if ("board_parts" in cue) == ("board_line" in cue):
        raise ValueError(f"Expected one board schedule for {cue['label']}")
    if cue.get("split_sum") and cue.get("board_steps") != [2]:
        raise ValueError(f"A two-term sum needs two word cues for {cue['label']}")
    board_lines = cue["board_parts"] if "board_parts" in cue else [cue["board_line"]]
    if "board_parts" in cue:
        from board import BOARDS
        expressions = 1 + BOARDS[cue["board"]].count(r"\qquad")
        steps = cue.get("board_steps", [1] * expressions)
        if (len(steps) != expressions or not all(type(s) is int and s>0 for s in steps)
                or len(board_lines) != sum(steps)):
            raise ValueError(f"Equation parts do not match {cue['board']}")
    elif "board_steps" in cue:
        raise ValueError(f"A sequential calculation needs board_parts for {cue['label']}")
    offsets = cue.get("board_words", [0]*len(board_lines))
    board_frames = [word_frame(line,word) for line, word in zip(board_lines, offsets, strict=True)]
    if board_frames != sorted(set(board_frames)):
        raise ValueError(f"Equation reveals must use successive frames for {cue['label']}")
    timing["board_ms"] = [frame * 1000 // FPS for frame in board_frames]

    # Two parts of the drawing may be named within the same sentence. A
    # separate cut at each word avoids splitting that sentence across captions.
    changes = cue.get("diagram_words", [])
    if changes and any(k in cue for k in ("cuts", "motion_words", "motion_stops")):
        raise ValueError(f"Conflicting diagram schedules for {cue['label']}")
    stops = cue.get("motion_stops", [1]*count)
    cuts = cue.get("cuts", [])
    if (len(stops) != count or stops[-1] != 1 or sorted([0, *stops]) != [0, *stops]
            or any(i not in range(count) for i in cuts)):
        raise ValueError(f"Invalid animation stops for {cue['label']}")
    motion = {start: 0. if changes or "motion_stops" in cue else 1.}
    for position, (line, word) in enumerate(changes, 1):
        frame = word_frame(line,word)
        if frame < start or (position > 1 and frame <= max(motion)):
            raise ValueError(f"Diagram cues out of order for {cue['label']}")
        motion[frame] = position/len(changes)
    timing["diagram_ms"] = [f * 1000 // FPS for f in motion if f != start]
    previous = motion[start]
    for i, stop in enumerate(stops if not changes else []):
        if stop == previous:
            continue
        word = cue.get("motion_words", {}).get(str(i), 0)
        first = word_frame(i,word)
        if i in cuts:
            motion[first] = stop
            timing["diagram_ms"].append(first * 1000 // FPS)
        else:
            last = min(timing["line_ends_ms"][i]*FPS//1000-1, first+4*FPS)
            # Let a moving diagram settle before a new expression appears.
            # Keep the word cue for the expression tied to the caption.
            for reveal in board_frames:
                if first <= reveal <= last:
                    last = reveal - round(.2*FPS)
            if last <= first:
                raise ValueError(f"Animation too short for {cue['label']}")
            for frame in range(first+1, last+1):
                motion[frame] = previous + (stop-previous) * (frame-first)/(last-first)
        previous = stop

    states = []
    for frame in sorted(motion.keys() | set(board_frames)):
        if frame in motion:
            progress = motion[frame]
        states.append((frame, progress, sum(f <= frame for f in board_frames)))
    return states


# The first frame is the cue word. Leave the rest of the board unchanged
# while the new ink becomes legible over the next 0.4 s.
FADE = 11
SETTLE = 7


def strokes(cue, timing):
    for name, (row, word, seconds) in cue.get("mark_words", {}).items():
        first = math.ceil(timing["word_starts_ms"][row][word]*FPS/1000)
        yield name, first, first+round(seconds*FPS)


def quiet_frames(timing):
    for a,b in zip(timing["line_ends_ms"], timing["line_starts_ms"][1:]):
        if b-a >= 1500:
            yield from range(a*FPS//1000, math.ceil(b*FPS/1000))


def equation_slide(cue, timing, states):
    """Reserve a continuous, gesture-free span, or dissolve between layouts."""
    count = cue.get("retain", 0)
    if not (count or cue.get("slide_pair")):
        return None
    reveals = [ms*FPS//1000 for ms in timing["board_ms"]]
    target = cue.get("board_steps", [1])[0] if cue.get("slide_pair") else 0
    if target and (count or target >= len(reveals)):
        raise ValueError(f"Expected two independent expressions in {cue['label']}")
    first = reveals[target-1]+FADE+14 if target else states[0][0]
    last = reveals[target]-SETTLE
    busy = set(quiet_frames(timing))
    for (frame, p, _), (_, old, _) in zip(states[1:], states):
        if p != old:
            busy.update(range(frame-4,frame+5))
    for _,a,b in strokes(cue, timing):
        busy.update(range(a-2,b+3))
    # A centered expression moves a shorter way than a full panel crossing
    # the board. A pair must also separate vertically before it can stack.
    ideal, minimum = [(25,21), (37,29), (46,38)][count]
    for length in range(ideal, minimum-1, -1):
        for end in range(last, first+length-1, -1):
            if busy.isdisjoint(range(end-length,end+1)):
                return end-length, end
    return None


def ease(t):
    """Cosine acceleration and braking with a steady middle speed."""
    if t <= 0 or t >= 1:
        return min(1.,max(0.,t))
    if t > .5:
        return 1-ease(1-t)
    ramp = .28
    distance = (t-math.sin(math.pi*t/ramp)*ramp/math.pi)/2 if t < ramp else t-ramp/2
    return distance/(1-ramp)


def board_frames(cue, timing, states):
    """Interleave diagram, equation and pen keyframes on one timeline."""
    slide = equation_slide(cue, timing, states)
    changes = {frame: (progress, visible) for frame, progress, visible in states}
    frames = set(changes)
    first = states[0][0]
    reveals = [ms*FPS//1000 for ms in timing["board_ms"]]
    quiet = set(quiet_frames(timing))
    for reveal in reveals:
        frames.update(range(reveal,reveal+FADE))
    # Retire superseded work before the carried formula crosses it. With
    # very short leads dissolve into the settled layout instead of racing.
    retire = first
    if slide:
        start, end = slide
        frames.update(range(start+1, end+1))
        if cue.get("retain"):
            retire = max(first, start-FADE)
            while not quiet.isdisjoint(range(retire,retire+FADE)):
                retire -= 1
    if first:
        frames.update(range(retire,retire+FADE+1))
    gestures = list(strokes(cue, timing))
    for name,a,b in gestures:
        if (b-a < 12 or b*1000 > timing["speech_end_ms"]*FPS or
                not quiet.isdisjoint(range(a,b+1)) or any(a < f <= b for f in changes)):
            raise ValueError(f"No still interval for {name} in {cue['label']}")
        frames.update(range(a,a+9))
        frames.update(range(b-6,b+1))

    links = []
    for reveal,offset,*boxes in cue.get("term_links", []):
        a = reveals[reveal-1]
        b = min(a+48, timing["speech_end_ms"]*FPS//1000,
                reveals[reveal]-1 if reveal < len(reveals) else a+48,
                min((f for f in quiet if f > a),default=a+48))
        if b-a < 20 or not -cue["retain"] <= offset < 0:
            raise ValueError(f"Invalid term link in {cue['label']}")
        links.append((a,b,offset,boxes))
        frames.update(range(b-10,b+1))

    for frame in sorted(frames):
        if frame in changes:
            progress, visible = changes[frame]
        slide_pos = ease((frame-start)/(end-start)) if slide else 1.
        marks = [(name,ease((frame-a+1)/9),ease((b-frame)/7))
                 for name,a,b in gestures if a <= frame < b]
        ink = min(1., (frame-reveals[visible-1]+1)/FADE) if visible else 1.
        remaining = 1-ease((frame-retire+1)/FADE) if first else 0.
        accents = [(offset,boxes,min(ease((frame-a+1)/FADE),ease((b-frame)/11)))
                   for a,b,offset,boxes in links if a <= frame < b]
        yield frame, progress, visible, slide_pos, marks, (ink, remaining, accents, bool(slide))


def write_stage_frames(work, key, lesson, step, timing, onsets):
    from board import diagram, render_card
    cue = lesson["cues"][step]
    states = list(board_frames(cue, timing, stage_frames(cue, timing, onsets)))
    end_frame = timing["end_ms"] * FPS // 1000
    entries = []
    last = None
    for i, (frame, progress, visible, slide, marks, effects) in enumerate(states):
        next_frame = states[i+1][0] if i+1 < len(states) else end_frame
        if progress != last:
            art = diagram(key, lesson, step, progress)
            last = progress
        name = f"stage-{step}-{i}.png"
        render_card(key, lesson, step, work / name, progress, visible, slide, marks, effects, art)
        entries += [f"file '{name}'", f"duration {(next_frame-frame)/FPS:.4f}"]
    return entries



def build(key, lesson, output, captions_only=False):
    timing_file = SOURCE / "timings" / f"{key}.json"
    clock = json.loads(timing_file.read_text(encoding="utf-8"))
    stages = clock["stages"]
    if (not stages or stages[0]["start_ms"] != 0
            or clock["duration_ms"] != stages[-1]["end_ms"]
            or any(a["end_ms"] != b["start_ms"] for a,b in zip(stages, stages[1:]))):
        raise ValueError(f"Non-contiguous timeline in {key}")
    for stage in stages:
        if (stage["start_ms"] % 40 or stage["end_ms"] % 40
                or stage["start_ms"] >= stage["end_ms"]
                or stage["line_starts_ms"] != [row[0] for row in stage["word_starts_ms"]]
                or stage["speech_end_ms"] != stage["line_ends_ms"][-1]
                or stage["speech_end_ms"] > stage["end_ms"]):
            raise ValueError(f"Invalid stage timestamps in {key}")
    captions = timed_captions(lesson, stages)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        track = work / "clip.vtt"
        track.write_text(captions, encoding="utf-8")
        if not captions_only:
            entries = []
            for step, timing in enumerate(stages):
                entries.extend(write_stage_frames(work, key, lesson, step, timing, timing["word_starts_ms"]))
            # A final frame at the end timestamp sets the duration of the last still.
            entries.append(entries[-2])
            (work / "frames.txt").write_text("\n".join(entries) + "\n", encoding="ascii")
            ffmpeg(work, "-filter_threads", "1", "-threads", "1", "-f", "concat", "-safe", "1",
                   "-i", "frames.txt", "-map", "0:v:0", "-an", "-sn", "-dn",
                   "-map_metadata", "-1", "-map_chapters", "-1",
                   "-c:v", "libx264", "-threads", "2", "-preset", "superfast", "-crf", "17",
                   "-tune", "stillimage", "-pix_fmt", "yuv420p", "-vf", f"format=yuv420p,fps={FPS}",
                   "-t", f"{clock['duration_ms']/1000:.4f}", "-movflags", "+faststart", "clip.mp4")
            ffmpeg(work, "-xerror", "-threads", "2", "-i", "clip.mp4", "-f", "null", "-")
            (work / "clip.mp4").replace(output / f"{key}.mp4")
        track.replace(output / f"{key}.vtt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="*", metavar="CLIP",
                        help="Clip names from films.json, e.g. u03-summary (default: all)")
    parser.add_argument("--captions-only", action="store_true", help="Update only WebVTT files")
    parser.add_argument("--output", type=Path, default=MEDIA, help="Output directory (default: media)")
    args = parser.parse_args()
    lessons = json.loads((SOURCE / "films.json").read_text(encoding="utf-8"))
    selected = args.clips or sorted(lessons)
    for key in selected:
        if key not in lessons or not re.fullmatch(r"u\d{2}(?:-[a-z]+)?", key):
            parser.error(f"Unknown clip {key!r}")
    args.output.mkdir(parents=True, exist_ok=True)
    for key in selected:
        build(key, lessons[key], args.output, args.captions_only)


if __name__ == "__main__":
    main()
