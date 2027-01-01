# Pilot one unit

A machine accepts two tiles if their shapes match and their patterns differ.

1. **Lesson.** Start with a striped circle and a dotted circle. Replace the second circle with a dotted square. Pause for a prediction. Which condition changed?
2. **Checkpoint.** Would the machine accept two striped triangles? Ask why matching shapes alone are insufficient.
3. **Practice.** Give a striped circle, a striped square and a dotted triangle. Change one feature to make exactly one valid pair. Ask the learner to check all three pairs.

Changing the triangle to a circle works. Accept any solution that passes all three checks.

For optional help, work through two solid squares and a striped square. The striped square forms a valid pair with each solid square. Ask which pairs remain if one solid square becomes a solid circle. Then return to the original three tiles with the learner's changes intact.

## Teach a proof

Use the same sequence when the task is to justify a step.

1. **Prelecture.** For positive real numbers, does `x² = y²` imply `x = y`? Factor the difference as `(x − y)(x + y) = 0`. Pause before choosing the zero factor. Underline the hypothesis that guarantees `x + y > 0`.
2. **Checkpoint.** Allow negative inputs. Find the first invalid inference and give an example. The factorization still holds. Taking `x = −3` and `y = 3` makes the sum zero.
3. **Homework.** Prove the claim for nonnegative inputs. A complete argument handles the case `x + y = 0` before dividing. Nonnegativity then forces both numbers to be zero. Otherwise the original argument applies.

Ask the learner to compare their proof with both cases. A correct conclusion alone gives no evidence that the boundary case was considered.

## Map the material

Review the permitted inputs and intended audience before opening files or indexing a directory. Work from a separate folder containing just those inputs. Keep account exports, student work, private recordings and confidential assessments out of it. Permission to inspect a source may exclude redistribution.

Match each prompt, figure and key by givens, units, conventions and variant. Record any mismatch in the [unit brief](../assets/unit-brief.md). Keep source numbering, display order and response IDs independent. Count a shared assignment once and test the route from each contributing lesson. Check the reverse direction too. Every published item should have a permitted source or an original author.

Suppose a worksheet inserts a warmup before a task called **Tile pairs**. The task is now item 4 and the matching key still says 3. Confirm the three tile descriptions, record both positions and keep the response ID `pairs`. Link the task to every lesson it draws on and schedule it after the last prerequisite. Follow each hint to make sure the learner already knows the method.

Before expanding the pilot, try a shared task or one supplied only as a diagram. Check each subpart and the printed version. Record what you verified, what is missing and what you could not inspect. When estimating time, count a shared task once and apply playback speed only to viewing time.

### Choose what to keep

1. **Decide field by field.** In the private source map, record the origin, permission and intended use of each lesson, prompt, key, figure and media layer. Student access to an assignment bank does not establish redistribution rights. Review independently authored lessons separately, even when they share a page with restricted questions.
2. **Keep cleared work.** Preserve original explanations, equations, examples, drawings and retry logic wherever permissions allow. Check embedded labels, hints and answer data too. Replace a restricted prompt with a fresh case that tests the same decision. Recalculate the key and test the feedback.
3. **Replace only the affected layer.** If the recording cannot travel but the board and script can, render the board silently and time new captions to its reveals. If a figure is restricted, draw an original example from cleared facts. Recheck labels, timing, links and print.
4. **Document the result.** Include required credits, licenses and changes. Leave unresolved components out of the shared copy, record permission gaps privately and check that each retained lesson still works on its own.

## Open the unit

Begin the first assigned clip with a concrete decision. For example, “Today we'll decide which pairs the sorter keeps. These circles have different patterns. Watch what happens when one circle becomes a square.” Hold the patterns steady. Ask for a prediction before showing the machine's response. Use the same sequence in captions for a silent lesson.

Play from zero, then follow the first question through to independent practice. Could a learner explain what changes and why? In a narrated course, listen once without the picture. Read the transcript separately. Keep the answer out of the poster, navigation, image description and early captions.

Read the introduction and first case together. Cut a greeting, repeated setup or list of topics. A previous result can lead directly into the new problem. Keep an existing opening clip and stable link if the introduction fits there. Check every unit in assigned order, including units with optional material before the first clip.

## Name slides for review

Name each slide by topic and distinguishing condition. **Matching shapes** and **Patterns on matching shapes** give a returning learner two distinct destinations. Keep questions inside the lesson and out of titles. Read the menu by itself and compare the titles with the page headings and player labels.

After a rename, try both the thumbnail and the title. Reopen the phone menu and look for the selected row. Follow a timed bookmark from the previous version. A change in wording should preserve the slide ID, playback position and answers. When a clip changes length, map the bookmark to the same reasoning step.

## Draw the board

Create original artwork on a 4∶3 board. At 960 × 720, keep the upper two thirds white and fade the lower third smoothly to pale sky blue. Group the diagram and calculation above the caption area. Use a white background for standalone question figures and print.

Use a regular humanist sans serif for short labels and a serif math face for equations. Set variables in italics and units upright. Start with 24 px labels and dark 2 px strokes at this size. Scale the strokes with the board and thicken any lines lost after encoding or shrinking to phone width. Check subscripts, minus signs and decimal points. Use only fonts licensed for the intended delivery.

## Stage a calculation

1. Lay out the finished diagram and expressions above the captions and controls. Keep labels short and use a shape or line pattern alongside color. Label each axis with the quantity and applicable units from its first appearance, including in interactive plots and solutions.
2. Hold the geometry still while doing the arithmetic. Say the signs, units and grouping. Keep the previous equation visible, stack wide lines and mark one substitution at a time. Let a moving line settle before revealing the next term on its spoken cue. Clear steps that depend on a discarded assumption.
3. Check the opening frame, the busiest step and the poster after rendering. Inspect small diagrams and dense figures in print and on a phone. Stack independent plots without losing scales or labels. Try enlarging the figure by keyboard and returning focus to the question.

### A changing rate

A tank holds 12 L at minute two. A pump then drains 3 L per minute. Show the point `(2, 12)` on axes labeled **Time (min)** and **Volume (L)**. Ask how much remains at minute five. Leave the point and axes still for five seconds. Keep the endpoint and its caption hidden.

| Spoken cue | What changes on the board |
|---|---|
| “The pump starts at minute two.” | Trace the interval from two to five along the time axis. |
| “Five minus two gives three minutes of pumping.” | Show `5 − 2 = 3` below the graph. |
| “Subtract three liters for each of those three minutes.” | Keep the first line. Show `12 − 3 × 3` below it and briefly mark the matching duration. |
| “That leaves three liters.” | Reveal `= 3 L`, then draw the segment to `(5, 3)`. |

Ask what happens at minute seven. The tank reaches zero at minute six. Stop the falling line there and show why the rule changes. On an interactive version, vary the start time and check that the graph, labels and explanation agree.

Use a short dissolve if moving the first equation would force the next one to appear too soon. Keep unchanged terms fixed during substitutions. Split captions between thoughts, keep quantities with their units and start the result caption on the revealing word. Compare the delivered frames and transcript with the plan.

## Trace static pages

The [tracer](../scripts/trace_unit.py) requires Python 3.10+ and `lxml`. It reads HTML without running JavaScript. With the skill alone, run `python -B scripts/trace_unit.py path/to/index.html --openings 20` from the skill directory. In a full checkout, inspect the standalone examples from the repository root.

```sh
python -B convert-course/scripts/trace_unit.py examples/ece210/index.html --openings 20
python -B convert-course/scripts/trace_unit.py examples/ece313/index.html u01 --openings 20
```

The tracer follows each unit's first prelecture link under `#catalog` in the standalone examples and courseflow's engineering layout. It reports the opening goal when present, caption blocks beginning in the first 20 seconds and the next lesson question. Supply a unit ID to limit the review. Check actual playback separately.

For a full trace, use the `outline.csv` from a courseflow build or save a UTF-8 CSV with one row per page in teaching order. Keep the `print` column even when empty. Repeat shared practice pages under each unit.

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
python -B convert-course/scripts/trace_unit.py path/to/outline.csv --openings 20
```

`--openings` uses the first assigned lesson clip and skips optional slides marked `data-practice`. It reads local WebVTT tracks, silent courseflow rehearsals and the embedded caption templates in standalone editions.

`--details` adds prompts, choices, review links and caption paths for pages with the markup below. Keep traces private. Visible text can contain personal details.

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

The [cue sheet](../scripts/cue_sheet.py) lists WebVTT captions overlapping a time range in seconds. Add a catalog to compare captions with scheduled reveals. Run the following commands from the repository root or omit `convert-course/` from inside the skill directory.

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

`--min-lead 1` requires word times and flags second or later reveals in each passage when the caption appears at least a second early. Here “patterns” appears 2.4 seconds early. Split the caption if it gives away the answer. Rebuild any embedded tracks and timed links after changing captions or timing.

## Match the response to the task

| Task | Response | Check |
|---|---|---|
| One quantity | One labeled field with the unit alongside. | Accept equivalent expressions. Show the interpreted value. Check zero and values just inside and outside the tolerance in the displayed unit. |
| Several decisions | One control for each independent result. Use a set of checkboxes when the answer is the complete set. | Mark only attempted results. Check whether selecting too many choices can earn credit. |
| Sketch or argument | Drawing with undo and a text alternative, or written steps. | Preserve the full reasoning task. Offer a worked comparison and criteria when automatic grading is unreliable. |

## Test a retry

Change the [tank example](#a-changing-rate) to a tank holding 20 L at minute two and draining 4 L per minute. Ask for elapsed pumping time by minute five, remaining volume then and the minute the tank empties.

1. Enter `3` min and `0` L, leaving the last field blank. Mark the duration correct and the volume incorrect. Keep the blank open and the solution hidden.
2. Offer “Which interval did you multiply by the rate?” Link to the start of the earlier example. Return to the volume field with the draft intact. Editing optional notes should preserve the grade. Changing a graded value should clear stale feedback.
3. Retry with `20 − 4 × 3` entered as `20-4*3`. Expect 8 L. The last field still needs an answer. Enter `7` and check that the solution explains the difference between five minutes of pumping and minute seven on the clock.
4. Show each attempt in **Your submissions**, newest first. Open the first tab with the keyboard. Its feedback should explain the earlier error while the editor retains the latest answer and grade. Reload and reopen the result. The attempt count should stay unchanged.

On a separate attempt request the solution immediately after a mistake. Check that the explanation includes the method and units. Inspect hint text, accessible descriptions and the default print view for premature answers.

## Restore work across revisions

- **Assignment link.** Open the first assigned problem and restore drafts and sketches in place. Keep the outline free of resume and reset controls.
- **Direct link.** Open the specified part or playback time. Visit a hint in a different activity, reload and use the return link to reach the same draft.
- **Two tabs.** Open both before typing. Save drafts on different problems and reload both. Test unavailable storage with fictional data. Explain how to preserve a draft if saving fails.
- **Changed field.** When one written response becomes several decisions, give the new fields fresh IDs. Show the previous response separately. Verify that each new field starts empty and ungraded and that both versions survive a reload.

## Check the player

1. Start at rest. Wait for **Play**. Put speed immediately before **CC** in the engineering playbar. Test a quarter-step increase and the wrap from 2× to 0.5×. Keep the transcript and **Pause after each idea** below the picture.
2. Seek from the end of a long transcript, once playing and once paused. Bring the board into view, preserve the play state and highlight the current passage. Switch slides and check that the old clip stops.
3. Find a two-line caption. Show and hide the controls, change speed and caption size, then try fullscreen and a phone in both orientations. Check that the board, captions and controls remain distinct. Verify preferences after opening another example and reloading.
4. After timing edits, compare the external WebVTT and embedded captions where both exist. Check a seek from disk and through the local server. A visual-only repair should preserve caption times and the duration of prediction pauses.

## Before sharing

- **Navigation.** Use an isolated browser context with fictional data. Test keyboard focus, zoom, Back and Forward, a mobile menu and an old timed link. Return from a unit to its expanded outline. Check that expanding sections preserves open units and closing sections clears them. Let controls show their state. Omit duplicate labels and routine status messages. Print with answers hidden and shown.
- **Playback and drafts.** Follow the [player checks](#check-the-player) and [retry sequence](#test-a-retry). Restart the delivered site at the same address and port. Confirm a saved draft, a caption and a direct link to an assignment.
- **Delivery.** Inspect the exact files to be shared, including metadata, comments and embedded data. Confirm rights for text, drawings, voices and fonts. Include attribution and licenses. Exclude private inputs, reports, identifiers, models and caches. Try the offline copy with external requests blocked, from disk and through the local server where supported.
- **Evidence.** Record automated checks, playback observations and unaided learner trials separately. Report coverage, grading methods, unresolved issues and anything left untested.
