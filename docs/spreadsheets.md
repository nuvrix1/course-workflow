# Author from CSV

Use one row per spoken cue or answer field. Builds read the latest tables. Only compiled slides appear on the site.

## Build the parcel workshop

```sh
python -B -m courseflow init ../parcel-room --template workbook
python -B -m courseflow route ../parcel-room flags --details
python -B -m courseflow build ../parcel-room ../parcel-site --strict
python -B -m courseflow check ../parcel-site
```

Open `../parcel-room/tables/flags.csv`. In the first cue, change “The rest are fine.” to “The others are fine.” Rebuild and check the transcript.

Import columns as text. Keep the exact header and export comma-separated UTF-8. Quote cells containing commas or double quotes and double internal quotes. Write math with single backslashes and no leading equals sign.

## Arrange the slides

The [parcel lesson](../courseflow/examples/workbook/activities/parcels.json) places a problem between two boards. Paths start at the project root.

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

Each file expands in place. Keep slide and part IDs unique within an activity. Mix in [film slides](format.md#specify-a-diagram) for custom diagrams.

## Write a narrated idea

Follow [flags.csv](../courseflow/examples/workbook/tables/flags.csv). Keep rows for a slide together.

| Column | Value |
|---|---|
| `slide`, `title`, `alt` | Repeat the slide ID. Give its title and description on the first row. |
| `cue`, `label` | Stable cue ID and optional transcript label |
| `say` | Words as spoken, including quantities and units |
| `write`, `formula` | One line of text or math. Leave both blank to explain existing work. |
| `at` | Unique spoken phrase that reveals the line. Defaults to the first word. |
| `keep` | Keep zero to two previous lines when adding a line. Defaults to zero. |
| `predict`, `answer` | Set `predict` to `yes` on a question and `answer` to `yes` on a later reveal. |
| `hold`, `speed` | Optional pause in seconds and [speech speed](narration.md) |

## Add practice

In [reverse.csv](../courseflow/examples/workbook/tables/reverse.csv), two fields share a submission. Group rows by slide and part. Repeat `title` and `stem` per slide, and `prompt`, `hint` and `solution` per part.

- Enter a plain ID for `choice` or `select`. Put the ID-to-label map in `choices` as JSON.
- Use [JSON keys](format.md#questions-and-answers) for `number`, `complex`, `multi` and `short`. Enter values directly. For `multi`, supply the `choices` map too.
- For `written` or `sketch`, leave `answer` blank and supply a `rubric`. Verify all graded answers independently.

For custom tolerances, diagrams or tailored feedback, convert [a table](../templates/exercises.csv) once. Run this from the checkout, then reference `shelf` in `course.json` and edit the JSON.

```sh
python -B -m courseflow bank templates/exercises.csv ../parcel-room/activities/shelf.json --title "Shelf counts" --minutes 5
```
