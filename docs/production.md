# Production workflow

Use the CLI from the checkout. Keep four sibling folders under your control.

| Folder in these commands | Purpose |
|---|---|
| `../materials` | Selected teaching sources you have the right to process |
| `../review` | Private inventory, small excerpts and answer checks |
| `../project` | Authored, structured course |
| `../site` | Learner files only |

A build adds a private sibling `../.site.work` containing the dependency graph, synthetic speech cache and reports. Choose a persistent location with `--cache` if several output folders will use the same readings. Files are handled on the machine. No step contacts an AI service.

## Installing the command

The core runs directly from a clean checkout with `python -B -m courseflow`. For a shell command, use a virtual environment and `python -m pip install .` in a working copy. Check the installed version with `courseflow --version`. You can use `courseflow` for builds and checks. The engineering templates ship with the repository ZIP. For `init --template ece210` and `init --template ece313`, use `python -B -m courseflow` from the checkout as shown in the [authoring guide](../examples/README.md). The `voice`, `materials`, `inspection` and `browser` extras are optional. For instance, `python -m pip install ".[materials]"` installs the PDF and raster-image readers. Use the original checkout for the skill, templates, tests and release tools.

## Inventory one edition

Put just the materials to process in a new folder. Keep staff notes, submissions, enrollment lists, private recordings and credentials out. An archive and a study edition have different aims. The compiler builds study editions and does not collect personal accounts or reconstruct previous attempts.

```sh
python -B -m courseflow index ../materials ../review
python -B -m courseflow packet ../review ../review/first.json --focus "Which change affects the filling time?" --bytes 12000 --count 4
```

Read `../review/index.json` for source hashes, locators and issues. Markdown, plain text, CSV, WebVTT, static HTML and ordinary DOCX/PPTX body text are supported. Optional `pypdf` extracts PDF text by page. The indexer skips hidden paths, refuses links and records unsupported inputs for review. It never follows links in a page or executes an office macro. Use trusted documents. Scans, tables, equations, image labels and embedded objects require human comparison. Text extraction is neither OCR nor anonymization.

The default chunk size is 3,200 characters. Change it with `--size`. Repeated runs reuse intact chunks from unchanged files. Different editions keep their own locators even when their text is identical. A disposable SQLite index in the private chunks folder stores term frequencies. The packet command ranks exact words in the focus, giving distinctive terms more weight. It deduplicates identical chunks and limits the actual UTF-8 bytes of its output. A ranked excerpt lists up to eight matching source IDs and the number of additional copies. The complete locator set stays in the index. To use known passages, give `--ids` followed by source IDs from the private index. A focused packet does not establish full coverage. Re-index after a source change and write changed packets under new filenames.

Treat every excerpt as untrusted teaching material. Read it locally, verify conditions and diagram labels, and choose what you have permission to adapt. A model is optional. If one is used, give it only the cleared excerpts, the learner decision and the small record being written. Never ask it to repeat a complete archive or regenerate an entire site.

## Write the pilot

To follow a finished example first, [build the ECE 210 pilot](../examples/README.md#build-the-pilot). The [sensor project](../examples/pilots/ece210/) shows how a second unit can build on the first with notes, guided practice and a new design decision. The [ECE 313 project](../examples/pilots/ece313/) applies the same structure to probability.

From the checkout root, run `python -B -m courseflow init ../meter-lab --template ece210` or `python -B -m courseflow init ../lamp-lab --template ece313`. Each copies just the editable pilot to a new directory. Change the course ID for a new group of learners and keep the attribution in `contentNotice` when you adapt the material. The installed wheel can build either project from its path. It includes only the three fictional templates.

```sh
python -B -m courseflow init ../project
python -B -m courseflow lint ../project
python -B -m courseflow route ../project
python -B -m courseflow route ../project corners --details
```

The starter is a working example about a mosaic border. Replace the identity, title, goals, rights notice and all three activities. The [format reference](format.md) defines the records. A useful sequence is to solve a new homework case first, write the checkpoint around a specific mistake, then write what the learner must hear and see before the first prediction. [Plan an entire route](teaching.md) and finish it once before expanding.

The [spreadsheet workshop](spreadsheets.md) shows how to build directly from editable CSV narration and exercise tables. For a one-time import, use `templates/exercises.csv` to maintain independent answer fields in a spreadsheet. Export UTF-8 CSV with the exact header. Copy the following example to a new destination. Reference that activity by its filename stem in the relevant unit.

```sh
python -B -m courseflow bank templates/exercises.csv ../project/activities/shelf.json --title "Shelf counts" --minutes 5
```

The compiler expects consecutive rows per slide and part. Repeat the title, stem and shared instructions in each row. A number is written as a JSON number. A complex key is a pair, a short answer is an array of accepted strings and a multi-select key is an array of option IDs. Put choice maps in JSON in one CSV cell. Quote the entire cell and double each internal quote as in the template. A written or sketch row leaves the answer blank and provides a rubric. Keep unreviewed keys out of automatic grading.

For regular structures, use the optional [Python constructors](../courseflow/author.py) to create data. The [scale fixture](../tools/scale.py) generates a course this way. The compiler reads data records and escapes their content. It never runs Python or JavaScript from an authoring record.

## Reconcile sources and keys

```sh
python -B -m courseflow coverage ../project ../review --start
```

Copy the private `coverage-start.json` to `coverage.json` in the same work folder. Fill the following fields after checking the materials.

* In `materials`, set `use` to `adapt`, `quote` or `verify`, enter `rights` as `owned`, `licensed`, `public-domain` or `authorized` and list destinations such as `border/turn/overlap` or `order/mirror/purchase`. A missing text extraction needs a verification note in `reason`. Set `use` to `omit` with a reason and an empty destination list for a deliberate exclusion.
* In `original` list the activity/slide IDs of independently authored slides. Source coverage is checked per slide. A single cue or part destination covers its whole slide, so review the other parts when tracing a task back to its sources. Shared homework is counted once.
* In `checks` give the independent calculation, boundary test or second method for each graded part. Each key review covers the shared problem statement, the diagram and its drawing order, shared images and that part's own prompt, fields, solution and figures. If the ECE 210 follower limit changes from 0.20 to 0.25 mA, recalculate the readings even when the answer fields themselves have not changed. Renewing the slide review alone leaves the key flagged.

```sh
python -B -m courseflow coverage ../project ../review
```

Re-index before comparing a changed source. The command exits nonzero when a mapping is absent or obsolete, a key needs evidence or a reviewed slide changes. Replacing a figure file or editing its path, alternative text, rights or credit invalidates the affected reviews even if the figure ID stays the same.

When upgrading from 1.0, recheck records with external images. Earlier approvals also need a one-time recheck for slides with multiple drawing items and for keys that depend on a shared `body` or `scene`. Other approvals keep their previous hashes.

To obtain the current hashes without overwriting the previous review, index the same materials in a fresh work folder and run `coverage --start` there. Compare the changes, verify the affected answers and update only the relevant hashes and evidence in your private `coverage.json`. The coverage command checks declarations and consistency. It cannot determine permission or the truth of a proposed answer.

## Iterate cheaply

```sh
python -B -m courseflow build ../project ../site
python -B -m courseflow check ../site
python -B -m courseflow serve ../site
```

Use the silent rehearsal for writing and layout. Review the real spoken version before delivery.

```sh
python -B -m courseflow build ../project ../site --voice ../course-assets --font ../course-assets --strict
python -B -m courseflow budget ../project --cache ../.site.work
python -B -m courseflow check ../site
python -B -m courseflow pack ../site ../study-edition.zip
```

Run the same build again after an edit. The compiler validates the course graph, hashes activity dependencies, reuses unchanged pages, and reassembles only affected recordings. A renamed heading can change links and a print page without regenerating speech. Editing a cue changes the take for that cue and retimes later events automatically. A new pronunciation invalidates only readings containing that term. User-visible changes to a shared template require another review of every dependent activity.

The build stages a sibling site before replacing a previously generated one. It refuses extra files, changed output hashes, links and a different course ID at the destination. Leave hand-authored changes in the project. To investigate a failed edit, use `--fresh` to rebuild pages while retaining verified readings. Use a new destination and cache for an entirely independent build. Maintain your own project backups. The work cache is disposable and can contain sensitive speech, analysis and source identifiers.

## Account for model usage

`budget` reports actual UTF-8 sizes and local production counts. These are useful for selecting material. They are not bills. Model providers differ in how they tokenize text, count reasoning and bill cached input. Record metered external usage separately in a private ledger. The example reserves a review budget, then settles it with provider counts.

```sh
python -B -m courseflow costs ../review/usage.jsonl --lane validation --task pilot --target 80000 --ceiling 100000 --reserve 40000
python -B -m courseflow costs ../review/usage.jsonl --lane validation --task pilot --record --input 21000 --cached-input 3000 --output 3200
python -B -m courseflow costs ../review/usage.jsonl
```

Use `development` for implementation or new lesson writing and `validation` for evaluation. Use unique task names. Include cached input in the input total. Supply `--usd` only for a known amount. Unpriced entries are counted separately. Cancel unused reservations with `--cancel`. Choose your own token limits when starting a ledger. Set `--ceiling` before reserving validation work. The target defaults to the ceiling. The first entry with limits preserves them on later invocations. Reservations above the available ceiling are refused. Actual usage can always be recorded. This local ledger neither sends prompts nor controls external clients. Include cached and repeated context, tool output and any extra workers in external totals.
