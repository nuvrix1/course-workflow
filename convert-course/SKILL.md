---
name: convert-course
description: Build or review a course website from teaching materials. Map sources, design lessons and assessments, and check narration, feedback and revisions.
---

# Convert a course

Start with one task the learner should solve unaided. For a review, trace the lesson, checkpoint and task, then report the difficulty and how to test a fix. For a build, test one unit before expanding it.

## Plan the unit

Copy the [unit brief](assets/unit-brief.md) to a private directory. Confirm the edition, audience, permissions and output location. Map each source to a stable ID. Check figures and answer keys against the actual problem. Flag gaps and leave disputed answers ungraded.

1. **Practice.** Solve the task two ways or define a rubric. Offer optional help with different inputs.
2. **Checkpoint.** Change one condition. Ask for a prediction and a reason that rules out a likely mistake.
3. **Lesson.** Demonstrate the idea. Pause for a prediction, explain the result and test a boundary case.

Teach in reverse order. Keep practice separate from official assessments.

## Build or inspect

With this skill alone, use the [guide](references/production.md) to trace static pages and compare captions with planned reveals.

In a full checkout, try the starter in fresh directories from the repository root.

```sh
python -B -m courseflow init ../project
python -B -m courseflow route ../project corners --details
python -B -m courseflow build ../project ../site
python -B -m courseflow check ../site
```

Replace the starter with authorized material. Follow the [production steps](../docs/production.md) for source indexing, rehearsal and narration. The [engineering templates](../examples/README.md) use `courseflow`. The full offline editions have their own generators.

## Verify

- Rehearse before recording. Check titles, units, captions, transcript and playback. Test keyboard navigation, zoom and narrow screens.
- Submit correct, wrong and blank responses together. Follow a hint, return, retry and reload. Check drafts and earlier attempts.
- Revise from a backup. Preserve links and IDs unless a response changes meaning. Retest shared templates and try a fresh problem unaided.
- Distribute only approved files. Exclude private sources, account data, submissions, hidden identifiers and caches.

Report the entry point, rebuild steps, source coverage, grading and gaps. Separate automated checks from playback review and learner trials.
