# Author from tables

This route keeps the words and problems in small UTF-8 CSV files. The surrounding activity records arrange them in order. A build reads the current sheets, chooses screen positions, times the board, and creates matching question and print views. For free movement, charts and special diagrams, mix ordinary [film records](format.md#specify-a-diagram) with the sheets.

## Build the parcel workshop

```sh
python -B -m courseflow init ../parcel-room --template workbook
python -B -m courseflow route ../parcel-room flags --details
python -B -m courseflow build ../parcel-room ../parcel-site --strict
python -B -m courseflow check ../parcel-site
```

In the example, a scanner flags some parcels with bad seals and some with good ones. A learner must identify the group to draw from before dividing. The checkpoint reverses the selection. Homework introduces two selection methods that agree on the given counts but differ on a suitable counterexample.

Open the files under `../parcel-room/tables` in a spreadsheet or text editor. Import each column as text. Preserve the header and export with comma separators and UTF-8 encoding. A formula in these sheets is a typeset expression, with no leading spreadsheet equals sign. Keep mathematical backslashes single in CSV. Quote fields containing a comma or double quote. Record the answer itself instead of a spreadsheet formula or a reference to another cell.

Make one change in `flags.csv` and run the same build. For example, replace the last sentence of the first row with *The others are fine.* The lesson's page and transcript change. A voiced rebuild needs only one new reading.

## Arrange the slides

The [prelecture](../courseflow/examples/workbook/activities/parcels.json) interleaves two short boards with a decision. Each entry expands in place.

```json
{
  "title": "A scanner at the loading dock",
  "slides": [
    {"storyboard": "tables/flags.csv"},
    {"bank": "tables/first.csv"},
    {"storyboard": "tables/compare.csv"}
  ]
}
```

A path is relative to the project folder. Each entry uses one local CSV file. The files are private authoring inputs. Only the compiled slides appear in the site. The same table can be used by several activities. Keep the generated slide IDs and part IDs unique within each activity.

## Write a narrated idea

See [the first board](../courseflow/examples/workbook/tables/flags.csv) and [the comparison](../courseflow/examples/workbook/tables/compare.csv). One row gives one spoken idea. Consecutive rows with one slide ID share a board.

| Column | What to enter |
|---|---|
| `slide`, `title`, `alt` | Repeat a short ID on every row. Give the navigation title and accessible description on the first row of that slide. |
| `cue`, `label` | A stable cue ID and a short transcript label. An omitted label is derived from the ID. |
| `say` | Natural English. Write quantities and grouping as they should be heard. Avoid ambiguous trigger words. |
| `write`, `formula` | A short line of prose or one mathematical expression. Leave both empty to reason about existing work. |
| `at` | The unique spoken word or phrase that starts the new line. Leave blank for the first word. |
| `keep` | Number of earlier lines to keep, up to two. A blank starts a fresh board when there is new ink. |
| `predict`, `answer` | Use `yes` to pause for a prediction or to protect a result. Leave blank otherwise. Put the result on a later row. |
| `hold`, `speed` | Optional seconds of quiet and optional speech speed. See [narration](narration.md). |

## Add practice

Use the [single decision](../courseflow/examples/workbook/tables/first.csv), [two-field checkpoint](../courseflow/examples/workbook/tables/reverse.csv) and [independent assignment](../courseflow/examples/workbook/tables/inspect.csv) as models. Each row represents one field. Group rows by slide and part. Shared titles, stems, prompts, hints and solutions must agree within their group.

Use the key formats in [the production guide](production.md#write-the-pilot). For diagrams, custom tolerances, linked review cues, optional practice or feedback tailored to a specific distractor, use `courseflow bank` to produce a one-time JSON copy, then edit it as an activity. The original CSV remains untouched. Maintain one source of truth per exercise.

Before moving to another subject, change the project ID and course title. Replace the example goal, lesson, checkpoint and assignment together. Check both the solution and a counterexample independently.
