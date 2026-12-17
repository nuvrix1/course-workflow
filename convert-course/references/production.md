# Production guide

## Pilot a complete route

In this invented lesson, a machine accepts a pair of tiles if they have the same shape and different patterns.

| Activity | Learner experience | Evidence |
|---|---|---|
| Lesson | Show a striped circle with a dotted circle. Change the second tile to a dotted square. Pause before showing what happens. | The learner identifies which condition changed. |
| Checkpoint | Offer two striped triangles. Ask for a prediction and the reason. | A correct rejection mentions the matching patterns. A reason about shape alone fails to explain the result. |
| Practice | Give three tiles with no valid pairs. Ask the learner to change a single feature to form exactly one valid pair and to justify the choice. | Check every possible pair after the change. Accept different constructions supported by a complete argument. |

Try a striped circle, a striped square and a dotted triangle in the last task. Change the triangle to a circle. The two circles now form the only valid pair. An optional hint might ask which features an accepted pair must share. A worked example should use different tiles.

After the pilot, try a second unit that changes the type of response or shares an assignment. If a method first appears in the solution, decide whether to teach it earlier. If the checkpoint duplicates the assigned task, change what the learner has to infer.

## Map the inputs

Create a separate output tree. Give each activity, problem, group of submitted fields and individual response its own stable identifier. Match keys to the actual inputs and figures even when numbering differs. Review the original source when text extraction loses a label or a sign. Keep a record of omitted, reconstructed, disputed and newly written items. Leave unresolved keys out of automatic grading.

Build outline links, page titles, print views and transcript destinations from the same records. Treat lesson order and assignment membership as separate relationships. Count a shared set once, then list each contributing lesson. Keep term details and due dates configurable.

## Trace a static unit

The [tracer](../scripts/trace_unit.py) reads a local UTF-8 CSV and HTML. Place an outline such as `outline.csv` alongside the pages. Use the exact header and one row per page. Rows within a stage determine page order. Repeat the same page in another unit to represent shared practice. The final column is optional in content and required in the header.

```csv
unit,title,stage,page,print
tiles,Tile pairs,lesson,intro.html,
tiles,Tile pairs,checkpoint,check.html,
tiles,Tile pairs,practice,task.html,print.html
```

Use these commands from the repository root with paths to your own files.

```sh
python -B convert-course/scripts/trace_unit.py path/to/outline.csv
python -B convert-course/scripts/trace_unit.py path/to/outline.csv tiles --details
```

The first command lists units. The second prints the stages, slide titles, fields, teaching text, local review targets and caption paths. Remove `--details` to omit the teaching text and links. The tracer uses static markup and does not execute scripts. Adapt other formats to this structure before tracing.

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

- Use sibling `data-slide` containers or one whole page. The first `h1` or `h2` inside gives the title. Mark optional slides with `data-practice`.
- Give each `data-question` container a unique `id`. Mark graded fields with `data-kind` values such as `number` or `drawing`. Without those attributes, the tracer recognizes radio buttons, checkboxes, `data-numeric` and `data-written`. Use `question-prompt` for the question and `problem-base-question` for a shared stem.
- Reference existing local files inside the directory containing the outline. Page and print paths are relative to the outline. Links inside a page are relative to that page. Check fragments separately. A paired print HTML page should use the same question IDs. Compare discrepancies by content before adapting a key.
- Supply clean teaching pages. The tracer skips common form values, hidden markup and containers labeled `data-submission`, `data-feedback` or `data-solution`. Public-facing text can still contain private details. Treat generated traces as private working notes.

## Align the explanation

Script the reasoning before recording. Speak conditions, units and grouped expressions as they appear. Establish what stays fixed, then reveal one change at a time. Keep earlier working in view while it is useful and clear it when the assumptions change. If two lines need comparison, reserve space for both. Pause between a genuine prediction and its answer, including in captions.

Use authorized recordings. Listen to a difficult passage before batching. Recompute word timing after any speech or pause change. Check the explanation by ear and from the transcript independently. Update embedded caption copies when editing an external track.

The [cue sheet](../scripts/cue_sheet.py) reads WebVTT. A time filter includes overlapping intervals. Times on the command line are in seconds.

```sh
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --start 1 --end 3
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --catalog path/to/boards.json
python -B convert-course/scripts/cue_sheet.py path/to/tiles.vtt --catalog path/to/boards.json --min-lead 1
```

For a caption-only timeline, supply a file such as `tiles.vtt`.

```text
WEBVTT

00:00.000 --> 00:03.000
Compare the shapes. Compare the patterns.
```

With `--catalog`, use a JSON object keyed by the caption filename without its extension. Each cue describes one passage. The zero-based `board_parts` and `board_words` arrays select a phrase and word per reveal. Use `board_line` for a single phrase trigger. Word positions use whitespace splitting, and the caption and script tokens must agree exactly.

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

Place `tiles.timing.json` beside the caption file. Supply one stage per cue. All timing fields below are in milliseconds from the beginning of the recording.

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

Read a reveal's caption lead as its scheduled time minus the start time of the caption containing its trigger word. Here the second reveal has 2.4 seconds of advance text. The threshold filter lists second and later reveals within a passage that meet the chosen minimum. Inspect whether the early text gives away an answer. For a schedule without word times, omit `word_starts_ms` and the threshold filter.

Optional details include `retain` to keep one or two preceding boards, `slide_pair` for a pair within a cue and `diagram_ms` in each stage for diagram changes. Mark a term with `mark_words` on a cue, mapping its name to a phrase index, word index and duration in seconds. The timeline describes planned events. Verify motion, speech and readability in the final recording.

## Check the learner experience

### Navigation and media

Use concise topic labels in the outline. Repeat the same title in the slide and player. Mark the current item for assistive technology and retain focus on return. Check an old link after renaming a slide. Cache progress by stable ID so a renamed slide resumes at the same position.

Keep figures legible without distorting small images. Stack independent panels on narrow screens and retain shared scales. Label axes with quantities and applicable units throughout a reveal. Place a caption beside a scan if labels are missing. Check keyboard enlargement, focus restoration, narrow layouts and print.

Supply captions, transcript links, playback speed and a native fallback. Test two-line captions with the controls visible. Verify seeking while paused and while playing. Switching clips should silence the previous one. Ensure annotations and thumbnails leave predictions unanswered.

### Feedback and saved work

Give each independent result a labeled control. Show units alongside numeric inputs and test equivalent forms, zero and tolerance boundaries. Support sketches or written arguments when a single answer would lose the reasoning. Provide comparison criteria when a reliable automatic check is unavailable.

| Exercise | Expected behavior |
|---|---|
| Submit a mixture of correct, incorrect and blank answers. | Mark attempted fields independently. Keep the draft and hide the solution until success or a deliberate reveal. |
| Follow a hint into an earlier lesson and return. | Restore the exact part, any sketch and unsubmitted work. |
| Change an optional note, then a graded value. | Preserve the grade for the note edit and clear stale feedback on the graded edit. |
| Retry, review the first submission and reload. | Show the right feedback for each attempt. Keep the latest draft. Reopening the result creates no attempt. |
| Edit two tasks in separate isolated test tabs. | Preserve both drafts. Scope saved work to the correct course and edition. |
| Split one response into multiple fields during a revision. | Preserve earlier work separately. Give changed meanings new keys without transferring the old score. |

## Verify the delivery

Reconcile requested source items with generated pages, then check the reverse mapping. Count distinct activities, questions, fields and grading methods. Follow each critical hint to a method already taught. Try a new case independently.

Check links and anchors, media decoding, captions, fonts, print views and alternative text. Test the intended serving method in an isolated environment with disposable data. Check that saved work persists after restart and video seeking works. For offline delivery, verify a clean copy without outside network access.

Use a reviewed list of distribution files. Exclude private inputs, identifiers, histories, grades, submissions, build logs and caches. Inspect HTML comments, embedded state, document properties, filenames and media metadata. Confirm permission for every included asset. Record the entry point, rebuild steps, tested behaviors, gaps and any dependencies supplied separately.
