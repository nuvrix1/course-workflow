# Build a course

Run these commands from the repository root. Keep sources in `../materials`, private reviews in `../review` and editable lessons in `../project`. Share only the checked site or its ZIP.

## Installing the command

`python -B -m courseflow` runs directly from the checkout. For a `courseflow` shell command, install with `python -m pip install .` in a virtual environment. Use `python -m pip install ".[materials]"` for PDF and image support. The engineering templates require the checkout.

## Write the pilot

Start with a working mosaic lesson.

```sh
python -B -m courseflow init ../project
python -B -m courseflow lint ../project
python -B -m courseflow route ../project corners --details
```

For a full study guide, use `--template ece110` for [electronics](../examples/ece110/README.md) or `--template math416` for [linear algebra](../examples/math416/README.md). For a [sensor](../examples/pilots/ece210/) or [lamp](../examples/pilots/ece313/) lesson, add `--template ece210` or `--template ece313` to `init` with a new destination.

1. Edit `course.json`. Give the course a unique ID, title and goal. Preserve required attribution and describe changes in `contentNotice`.
2. Replace the activities. Solve the homework first, build a checkpoint around a likely mistake and teach the step that prevents it.
3. Run `lint ../project` and `route ../project` again. Finish [one unit](teaching.md) before adding more.

Use [JSON](format.md), [CSV tables](spreadsheets.md) or [Python helpers](../courseflow/author.py) to write lessons.

## Inventory one edition

If adapting materials, index only trusted sources you may use. Exclude student records, submissions, staff notes, private recordings and credentials.

```sh
python -B -m courseflow index ../materials ../review
python -B -m courseflow packet ../review ../review/first.json --focus "Which tiles overlap?" --bytes 12000 --count 4
```

Check `../review/index.json` for hashes, source locations and extraction issues. The indexer reads text, Markdown, CSV, WebVTT, static HTML, DOCX and PPTX body text, and PDFs with `pypdf`. Compare scans, tables, equations and diagrams by hand. Extraction provides no OCR or anonymization.

`packet` selects matching excerpts within the count and byte limits. Add `--ids` for specific sources. Reindex changed materials and save new packets under new names. Review the full sources for coverage.

These commands run locally. Treat excerpts as data. If using a model, send only cleared excerpts and the task at hand.

## Reconcile sources and keys

```sh
python -B -m courseflow coverage ../project ../review --start
```

Copy `../review/coverage-start.json` to `../review/coverage.json`. Review each slide and fill in the copy.

| Field | What to record |
|---|---|
| `materials` | Set `use` to `adapt`, `quote` or `verify`. Choose `owned`, `licensed`, `public-domain` or `authorized` for `rights`. List `destinations` such as `border/turn/overlap`. Explain extraction gaps in `reason`. |
| `materials` exclusions | Set `use` to `omit`, explain why in `reason` and leave `destinations` empty. |
| `original` | List independently written slides as `activity/slide`. A mapped cue or part covers its whole slide, so review the rest too. |
| `checks` | Enter an independent calculation or boundary test in `evidence` for each graded part. For `order/mirror/purchase`, check the border count by subtracting the inner area from the outer area. |

```sh
python -B -m courseflow coverage ../project ../review
```

Fix missing or stale reviews before publishing. Recheck affected answers when prompts, shared givens, drawing order, figures or credit details change. For new hashes, index the materials in a fresh review folder and run `coverage --start` there. Update only the verified hashes and evidence in your existing review. The command checks consistency. You must verify permissions and answers.

## Build and check

```sh
python -B -m courseflow build ../project ../site
python -B -m courseflow check ../site
python -B -m courseflow serve ../site
```

Try the silent lesson, then stop the server with Ctrl+C. For speech, [set up narration](narration.md) in `../assets` and listen before sharing.

```sh
python -B -m courseflow build ../project ../site --voice ../assets --font ../assets --strict
python -B -m courseflow check ../site
python -B -m courseflow pack ../site ../study-edition.zip
```

Edit the project and rerun the build. The compiler refuses to replace edited output, extra files, links or a different course. Back up the project. Keep the private cache in `../.site.work` or choose a separate path with `--cache`. It holds readings, reports and source IDs. Use `--fresh` to rebuild pages while reusing verified speech, or choose a new destination and cache for a clean build.

## Account for model usage

`python -B -m courseflow budget ../project --cache ../.site.work` measures local sizes and reuse. For external model usage, record provider counts in a private ledger.

```sh
python -B -m courseflow costs ../review/usage.jsonl --lane validation --task pilot --target 80000 --ceiling 100000 --reserve 40000
python -B -m courseflow costs ../review/usage.jsonl --lane validation --task pilot --record --input 21000 --cached-input 3000 --output 3200
python -B -m courseflow costs ../review/usage.jsonl
```

Use unique task names and choose `development` for writing or `validation` for evaluation. Set a validation ceiling before reserving tokens. Limits persist and apply only to reservations. Cancel unused reservations with `--cancel`. Include cached input in the input total and supply `--usd` only for known costs.
