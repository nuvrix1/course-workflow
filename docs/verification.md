# Verification

Run commands from the checkout root. Use Python 3.10+ with SQLite and keep outputs outside the checkout.

## Check the compiler

```sh
python -B -m unittest discover -s tests
python -B -m courseflow demo ../rehearsal --strict
python -B -m courseflow check ../rehearsal
python -B -m courseflow timeline ../rehearsal calibration deadline
```

`--strict` stops on warnings. `check` reopens the files and verifies hashes, links, captions and media. Install Pillow for image tests and `lxml` for the optional trace.

```sh
python -B convert-course/scripts/trace_unit.py ../rehearsal/outline.csv calibration --details
python -B convert-course/scripts/cue_sheet.py ../rehearsal/media/calibration--deadline.vtt
```

For your own course, run `python -B -m courseflow lint ../project` and [check the sources and keys](production.md#reconcile-sources-and-keys). Solve one problem independently. Follow each shared assignment from every unit that links to it.

## Verify the study guides

Check the two courseflow editions and inspect the first 20 seconds of each unit with the [conversion skill](../convert-course/SKILL.md). The opening review uses `lxml` and accepts a course index for all four editions.

```sh
python -B -m courseflow check examples/ece110/site
python -B -m courseflow check examples/math416/site
python -B convert-course/scripts/trace_unit.py examples/math416/site/index.html --openings 20
python -B convert-course/scripts/trace_unit.py examples/ece210/index.html --openings 20
```

The test suite rebuilds both sites from their editable sources and compares them with the checked-in files. It also checks independent calculations for all four courses.

Use Node 20+, Python 3.11+ and FFprobe. Omit `--media` to skip stream checks.

```sh
node --test tests/calculator.test.cjs examples/ece*/source/test_*.cjs
python -B examples/ece210/source/check.py --media
python -B examples/ece313/source/check.py --media
```

## Exercise the browser

These tests use isolated Playwright sessions. Run the [demo](#check-the-compiler) first.

```sh
python -m pip install "playwright>=1.55,<2"
python -m playwright install chromium
python -B tools/browser_check.py ../rehearsal --http
python -B tools/learner_check.py ../rehearsal --silent
python -B tools/browser_check.py examples/ece110/site
python -B tools/browser_check.py examples/math416/site --http
python -B examples/ece210/source/browser_test.py
python -B examples/ece313/source/browser_test.py
```

Try a wrong answer, follow a timed hint, then reload and check the draft. Test keyboard navigation, zoom, a narrow screen and print. For [narration](narration.md), pause at a prediction and check that the captions and board hide the answer until the reveal.

## Preview and deploy the study site

Use a new output directory and the [browser setup](#exercise-the-browser) above. The browser check builds the two small ECE 210 and ECE 313 pilots in a temporary folder outside the public site.

```sh
python -B tools/pages.py ../study-site
python -B tools/pages_check.py ../study-site
```

Pushes and manual runs on `main` in `nuvrix1/course-workflow` trigger [deployment](../.github/workflows/checks.yml). Both test jobs must pass and a fresh build must match the tested site digest. Pull requests and forks only run checks.

On the [live site](https://nuvrix1.github.io/course-workflow/), try a lesson and save a draft in each course. Confirm that `ece110/source/course.json`, `ece210/source/units.json`, `ece313/serve.py` and `math416/courseflow.json` return 404. Projects on the same Pages host share browser storage.

To host a fork, update the URLs in [index.html](../pages/index.html), `HOME` in [pages.py](../tools/pages.py) and the URL and path prefix in [pages_check.py](../tools/pages_check.py).

## Test scale and reuse

```sh
python -B tools/source_scale.py
python -B tools/scale.py --compare
```

These tests check that only changed sources need extraction and that incremental and clean builds match.

## Review a local release

Review [privacy and licenses](rights.md) and [approved paths](../CONTRIBUTING.md#prepare-reviewed-source). From a clean checkout, build and verify the source archive, then reproduce a course offline. Only run trusted archives.

```sh
python -B tools/release.py --strict --source-zip ../source.zip
python -B tools/release.py --verify ../source.zip
python -B tools/clean_course.py ../source.zip
```

The second build should write zero changed files. Inspect the source ZIP, playable site and any reading pack separately before sharing.
