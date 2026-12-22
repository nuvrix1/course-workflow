---
name: convert-course
description: Convert teaching materials into a course website or review an existing course. Use for source mapping, lesson design, narrated slides, assessments, feedback, and revision checks.
---

# Convert a course

Identify the task a learner should complete independently. Work backward to the decision the task requires and the experience that prepares the learner to make it.

## Work from a clean checkout

The conversion toolkit ships with a local compiler and a fictional course. In the full checkout, use the [ECE 210 walkthrough](../examples/README.md) as the primary example of a prediction, targeted feedback and an independent decision. Compare ECE 313 for a different subject. The editable projects in `examples/pilots` use the compiler. The complete offline courses in `examples/ece210` and `examples/ece313` have their own generators.

From the repository root run the following commands. In an installed environment the equivalent command is `courseflow`. If only this skill was copied, use the independent planning guide and inspection tools until the toolkit is available.

```sh
python -B -m courseflow init ../project
python -B -m courseflow route ../project corners --details
python -B -m courseflow build ../project ../site
python -B -m courseflow check ../site
```

Replace the starter records with the authorized material. Read the format and production guides in the toolkit's docs directory as needed. Keep private source inventories, generated websites and readings outside the source tree. For an existing site, start with the review commands and avoid overwriting a supplied project.

Use `index` once per changed source set. Select a bounded `packet` for one decision. Keep stable slide and response IDs. Work on a single activity file, using `board` for regular calculations, `film` for special motion and `bank` for a spreadsheet of checked problems. Use the workbook template for live CSV inclusions. Build a silent rehearsal before using the local speech renderer. Check the result with `timeline`, `coverage` and the browser tests. Reuse the private cache between edits. Reserve model work for explanations, misconceptions, original problems and decisions a deterministic check cannot make.

## Set the scope

- **Plan or review** a route through an existing course. Record the source, the decision to make, a concrete difficulty and a way to verify the proposed repair. Keep review work separate from edits.
- **Build** one representative unit through a lesson, a checkpoint and independent practice. Test the pilot before applying its structure to the remaining requested units.
- **Revise** from a restorable baseline. Inspect the preceding explanation, the reported issue and the next independent task. Keep existing links and saved work valid. Test other units that share any changed template.

Identify the supplied edition, the intended audience, reusable material, output location and distribution rights. For an archive, preserve variants and record unknowns. For a study edition, identify new explanations, exercises and solutions. Keep practice separate from official assessment. Exclude account state, submissions, personal notes, captured sessions and hidden identifiers from any distribution.

## Trace the sources

Use the [unit brief](assets/unit-brief.md) to map source items to stable destination IDs. Match keys by content and conditions. Track shared work separately from lesson order. Verify prerequisites in the order a learner encounters them. Flag missing figures, inaccessible passages and unverified answers.

If a teaching reference is available, follow one explanation through the question immediately after it and the independent problem that uses the same idea. Identify what the author demonstrates and what the learner must decide. Adapt that division of work to the target course. Use the [unit tracer](scripts/trace_unit.py) on compatible static pages. See the [guide](references/production.md) for a synthetic pilot and supported input formats.

## Plan backward

1. **Practice.** Solve the target problem independently and check the result a second way. Preserve its difficulty and the decisions the learner must make. Provide an optional worked example or guided case using different inputs. Fade guidance before the next independent attempt.
2. **Checkpoint.** Change a single meaningful condition. Ask for a prediction and a reason. Pair a plausible wrong answer with the intended explanation. If the explanation also supports the wrong answer, refine the question.
3. **Lesson.** Start with a concrete puzzle. Recall what learners already know. Ask them to make a prediction before revealing what changes. Explain the result and revisit the original puzzle. Test a boundary case.

Teach in the reverse order, from lesson to checkpoint to practice. Keep optional help outside the required path.

## Build and check

- Give each slide a descriptive navigation title that distinguishes it from its neighbors without giving away the result. Link each unit to its outline and each hint back to the exact task. Check labels, browser history, keyboard focus, narrow layouts and zoom.
- Keep the important conditions visible. Label scales and units from the first appearance of a plot. Match spoken words to changes in the diagram. Provide captions and a transcript. Use the [cue sheet](scripts/cue_sheet.py) to compare scheduled changes with caption timing. Verify the final recording separately.
- Choose one input for each independent decision. Mark only attempted fields. Provide a rubric for drawings or explanations that need judgment. Keep draft work when opening a hint. Show the solution after success or on explicit request.
- Try a correct, an incorrect and a blank field in one attempt. Correct the error, inspect the previous result and reload. Check that old answers stay separate from new tasks after a revision. Walk the next problem without hints.

Deliver the entry point, build instructions, source coverage, assessment methods and remaining gaps. Report required viewing, optional examples and solving time separately. Distinguish file checks from observed playback, author review and learner trials.
