# Pilot one unit

A machine accepts two tiles if their shapes match and their patterns differ.

1. **Lesson.** Start with a striped circle and a dotted circle. Replace the second circle with a dotted square. Pause for a prediction. Which condition changed?
2. **Checkpoint.** Would the machine accept two striped triangles? Ask why matching shapes alone are insufficient.
3. **Practice.** Give a striped circle, a striped square and a dotted triangle. Change one feature to make exactly one valid pair. Ask the learner to check all three pairs.

Changing the triangle to a circle works. Accept any solution that passes all three checks.

## Trace static pages

The [tracer](../scripts/trace_unit.py) requires `lxml` and reads HTML without running JavaScript. Save a UTF-8 `outline.csv` with one row per page in teaching order. Keep the `print` column even when empty. Repeat shared practice pages under each unit.

```csv
unit,title,stage,page,print
tiles,Tile pairs,lesson,intro.html,
tiles,Tile pairs,checkpoint,check.html,
tiles,Tile pairs,practice,task.html,print.html
```

Keep all files under the outline directory. Use paths relative to the CSV for pages and relative to each page for links. Run these commands from the repository root to list units and inspect one.

```sh
python -B convert-course/scripts/trace_unit.py path/to/outline.csv
python -B convert-course/scripts/trace_unit.py path/to/outline.csv tiles --details
```

`--details` adds prompts, choices, review links and caption paths. Keep traces private. Visible text can contain personal details.

```html
<section id="patterns" data-slide>
  <h2>Matching patterns</h2>
  <form id="pair" data-question>
    <p class="question-prompt">Will the machine accept two striped triangles?</p>
    <label><input type="radio" name="pair">Accept</label>
    <label><input type="radio" name="pair">Reject</label>
    <label class="reasoning">Reason <textarea></textarea></label>
    <div class="review-links"><a href="intro.html#rule">Review the rule</a></div>
  </form>
</section>
```

- Use one page or sibling `data-slide` sections. The first `h1` or `h2` supplies the title. Mark optional slides with `data-practice`.
- Give each `data-question` a unique ID. Reuse it in print to compare coverage. Verify link fragments and question content separately.
- For multiple fields, mark each with `data-kind` such as `number` or `drawing`. Use the class `problem-base-question` for a shared prompt.

## Check caption timing

The [cue sheet](../scripts/cue_sheet.py) lists WebVTT captions overlapping a time range in seconds. Add a catalog to compare captions with scheduled reveals.

```sh
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --start 1 --end 3
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --catalog path/to/boards.json
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --catalog path/to/boards.json --min-lead 1
```

Save this as `tiles.vtt`.

```text
WEBVTT

00:00.000 --> 00:03.000
Compare the shapes. Compare the patterns.
```

In `boards.json`, key each entry by the caption filename without its extension. Match script and caption words exactly, including punctuation. For each reveal, `board_parts` selects the line and `board_words` selects the word within it. Both count from zero and words split on whitespace.

```json
{
  "tiles": {"cues": [{
    "label": "Checking both conditions",
    "lines": ["Compare the shapes.", "Compare the patterns."],
    "board": "Two tiles",
    "board_parts": [0, 1],
    "board_words": [2, 2]
  }]}
}
```

Save `tiles.timing.json` beside `tiles.vtt`. Use one stage per cue and milliseconds from the start of the recording.

```json
{
  "stages": [{
    "start_ms": 0,
    "line_starts_ms": [0, 1500],
    "line_ends_ms": [1300, 3000],
    "word_starts_ms": [[0, 500, 800], [1500, 2100, 2400]],
    "board_ms": [800, 2400],
    "speech_end_ms": 3000,
    "end_ms": 4000
  }]
}
```

`--min-lead 1` requires word times and flags second or later reveals in each passage when the caption appears at least a second early. Here “patterns” appears 2.4 seconds early. Split the caption if it gives away the answer. Recheck playback after changing timing.

## Before sharing

- Check each source against the output and each answer against the problem. Count shared tasks once.
- Test links, focus, zoom, print, seeking and captions with controls visible. Try an offline copy with networking disabled.
- Check feedback on mixed attempts. A hint should return to the same field with the draft intact. Verify retries, saved work and earlier attempts after a reload.
- Review distribution rights and inspect filenames, metadata, HTML comments and embedded data for private details.
