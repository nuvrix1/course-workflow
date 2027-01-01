---
name: convert-course
description: Plan, build, review or revise a course website from teaching materials. Map sources, design lessons and assessments, and check unit openings, captions, diagrams, feedback and saved work.
---

# Convert a course

Start with one task the learner should solve unaided. Establish the edition, audience, intended use and destination. Use only sources cleared for the task. Keep original files intact and work outside the source checkout.

Before opening or indexing a collection, identify which inputs you may inspect. Then [decide what you can redistribute](references/production.md#choose-what-to-keep) separately for each component. Preserve authorized independent explanations, drawings, examples and feedback even when an adjacent assignment or recording must stay private.

- **Review.** Trace the lesson, checkpoint and independent task. Identify the passage or field, the decision a learner faces and how to test a fix. Leave the course unchanged.
- **Build.** Pilot a challenging unit through all three activities. Test a second case with a different difficulty before applying the design across the requested scope.
- **Revise.** Save a recoverable copy. Reproduce the difficulty, check the preceding explanation and the next independent task, then retest every affected template.

## Plan the unit

Copy the [unit brief](assets/unit-brief.md) to a private directory. [Match each prompt](references/production.md#map-the-material) to its figure and key by content. Track variants and shared assignments separately from slide order. Give each response a stable ID. Record gaps and leave disputed answers ungraded.

Follow one comparable explanation through the question that comes next. Which facts does the teacher supply? Which decision stays with the learner? Use the target course's conventions and level of difficulty. For a faithful archive, preserve observed variants and mark unknowns. Put new explanations and practice in a separate study edition.

1. **Practice.** Solve the task two ways or define a rubric. Offer optional help with different inputs. Model the strategy, guide a second case one decision at a time, then remove the help.
2. **Checkpoint.** Change one condition. Ask for a prediction and a reason. Try pairing a wrong choice with the correct reason. If they fit, sharpen the question.
3. **Lesson.** [Open the unit](references/production.md#open-the-unit) with the decision learners will make and a concrete example. Pause for a prediction, explain the result and test a boundary case.

Teach in **Prelecture → Checkpoint → Homework** order. Keep notes and optional help outside the assigned sequence. For a proof, [remove a hypothesis](references/production.md#teach-a-proof) and ask which line fails before requesting a counterexample.

## Direct attention

- **Opening.** In each unit's first assigned clip, say what learners will be able to do and show how the first case gets them there. Build from a familiar observation. Revisit the opening problem once the method is available.
- **Picture.** [Draw the board](references/production.md#draw-the-board) around the next decision. Label axes from the first frame. Finish diagram motion before starting a calculation. Keep earlier equations visible while they explain the next step.
- **Navigation.** Give each slide a descriptive topic title in the sidebar. Put the question inside the lesson. Mark the current activity and slide, and preserve direct links to the relevant part or time.
- **Feedback.** Make every assigned part answerable on the page. Check independent results separately. Keep blanks open, offer a hint after a mistake and leave the solution hidden until success or a deliberate request.

## Build or inspect

With this skill alone, use the [guide](references/production.md) to trace static pages, compare openings across units and check captions against planned reveals.

In a full checkout, try the starter in fresh directories from the repository root.

```sh
python -B -m courseflow init ../project
python -B -m courseflow route ../project corners --details
python -B -m courseflow build ../project ../site
python -B -m courseflow check ../site
```

Replace the starter with authorized material. The full checkout includes `docs/production.md` for source indexing, rehearsal and narration. See `examples/README.md` to edit the `courseflow` templates, including ECE 110 and MATH 416. The standalone ECE 210 and ECE 313 editions have separate generators.

## Verify

- Read the sidebar alone, then open a saved link. [Check the player](references/production.md#check-the-player) at the hardest transition. Compare the first reveal, caption, transcript, final picture and print copy.
- [Test a retry](references/production.md#test-a-retry) with correct, wrong and blank responses together. Follow a hint back to the draft, edit one field, inspect an earlier attempt and reload.
- Try a fresh problem unaided. Check prerequisites and look for answers exposed in prompts, captions or hints.
- [Check the delivery](references/production.md#before-sharing) in an isolated browser context. Test older bookmarks and saved responses. Distribute only approved files.

Report the entry point, rebuild steps, one complete learning path, source coverage, grading and gaps. Estimate assigned viewing, optional viewing and solving time separately. Separate automated checks from playback review and learner trials.
