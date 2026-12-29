# Verify a course and the toolkit

Use a fresh checkout. Run commands from its root, with work and output in sibling directories. The standard library handles the build, core tests, clean reproduction and scale tests. Python 3.10 or newer with SQLite is required. Use a recent browser with JavaScript, native MathML and SVG for the full player.

## Automated checks

The [Course checks workflow](../.github/workflows/checks.yml) runs on pull requests and pushes to `main`. The job checks the reviewed paths and course hashes, reproduces a fresh course from the source ZIP, runs the Python and JavaScript tests, and checks both complete sites with FFprobe. It builds the Python distributions in a temporary directory, creates both engineering projects from the checkout templates and tests the installed CLI on those projects and the demo. The verification and browser jobs have read-only repository access.

A parallel job installs Playwright and its headless Chromium build. It tests both pilots over loopback and walks through the two complete editions from local files and over HTTP. To repeat these checks locally, use the commands below. No voice assets or npm install are needed for the silent builds. Review content and permissions separately before sharing.

## Preview and deploy the study site

The [live site](https://nuvrix1.github.io/course-workflow/) opens with both courses in **Active Courses**. Moving a course to **Inactive Courses** changes only the course list in this browser. It preserves saved answers and lesson links.

The [Pages builder](../tools/pages.py) reads the source allowlist and verifies both complete course digests. It copies the landing page HTML, CSS, script and [social preview image](../pages/social-preview.png), along with the static course files and their licenses. It builds both silent pilots from reviewed project files in temporary directories. The builder checks the final file list, rejects links and reports a digest covering each path and its bytes. Source folders, server programs and working files stay outside the site.

The builder adds Open Graph and X card metadata to the four course and pilot outlines on Pages. It checks the [preview images](../pages/previews/) against their approved hashes and updates each staged pilot manifest to match its new outline. The offline editions keep their original HTML.

If you host a fork, update the absolute URLs in [the landing page](../pages/index.html), `HOME` in [the builder](../tools/pages.py) and the expected address and project prefix in [the browser test](../tools/pages_check.py).

Build into a new directory outside the checkout. The browser test uses Playwright and Chromium as described [below](#exercise-the-browser). It serves the new directory under the same project prefix as GitHub Pages and tests the course tabs, the voltage follower demo, both courses and both pilots.

```sh
python -B tools/pages.py ../study-site
python -B tools/pages_check.py ../study-site
python -B tools/pilot_check.py ../study-site/pilots/ece210 ../study-site/pilots/ece313
```

On a push or manual run on `main` in `nuvrix1/course-workflow`, both test jobs must pass. A fresh job rebuilds the site and compares it byte for byte using the digest from the browser job. Only this site directory goes into the Pages artifact. The deployment job runs in the `github-pages` environment with Pages and identity token permissions. Pull requests and forks run checks without deploying.

The repository uses GitHub Actions as its Pages source. Restrict the `github-pages` environment to `main`. After a deployment, try a lesson, a timed jump and a saved draft in each course. Confirm that `/course-workflow/ece210/source/units.json` and `/course-workflow/ece313/serve.py` return 404. Keep private data out of both the repository and the site. Project sites on the same GitHub Pages host share an origin, including browser storage.

## Check the compiler

```sh
python -B -m unittest discover -s tests
node --test tests/calculator.test.cjs
python -B -m courseflow demo ../rehearsal --strict
python -B -m courseflow check ../rehearsal
python -B -m courseflow timeline ../rehearsal calibration deadline
```

Node 20 or newer runs the standalone arithmetic tests without an npm install. Install Pillow to include the optional raster and metadata test. Install `lxml` from `requirements.txt` for the additional static tracer.

```sh
python -B convert-course/scripts/trace_unit.py ../rehearsal/outline.csv calibration --details
python -B convert-course/scripts/cue_sheet.py ../rehearsal/media/calibration--deadline.vtt
```

For an authored course, start with `lint` and [source reconciliation](production.md#reconcile-sources-and-keys). Follow one complete lesson and its first transfer problem. Check the source conditions, alternatives, units, keys and hint targets. Recalculate at least one answer with a different method. Replace provisional keys with self-check criteria when needed. Check every shared assignment from each of its contributing units.

The builder checks the site before replacing an earlier edition. The separate `check` command reopens all files without using the cache. It checks hashes, links, fragments, media paths, slide and print identities, caption copies, timeline ordering and PCM duration. In a strict build a pacing or narration warning stops publication. Review the actual result in addition to running the checks.

## Verify the engineering examples

The [walkthrough](../examples/README.md) builds the sensor and lamp examples from a current checkout. The v1.1.0 ZIPs retain the earlier player. The Python tests check the builds, timing, answer values, credit notices and reuse of unchanged output. They also [recalculate the final challenges](../tests/test_challenges.py) in both complete editions using a separate set of formulas. If you change a problem, check the new givens and update its calculation independently. Run the full editions’ site checkers from the checkout root.

```sh
python -B examples/ece210/source/check.py --media
python -B examples/ece313/source/check.py --media
node --test examples/ece210/source/test_numbers.cjs examples/ece313/source/test_numbers.cjs examples/ece313/source/test_experiments.cjs
```

Use Python 3.11 or later with FFprobe for these checks. Omit `--media` to skip stream inspection. For the separate browser walkthroughs, follow the [ECE 210](../examples/ece210/README.md) and [ECE 313](../examples/ece313/README.md) instructions from each edition's own folder.

## Exercise the browser

Install the optional test tools and engines once. A hosted Linux test runner may need additional browser libraries.

```sh
python -m pip install "playwright>=1.55,<2"
python -m playwright install chromium firefox webkit
python -B tools/browser_check.py ../rehearsal --http
python -B tools/learner_check.py ../rehearsal --silent
```

To try the [engineering pilot walkthrough](../tools/pilot_check.py), build fresh sites from the supplied examples. The script opens each site with its own loopback server and isolated browser context. It checks that a paused prediction shows the question while withholding the answer, then tries a wrong choice, follows a timed hint, returns to the saved draft and checks both attempts after a reload. It also tests the ECE 210 source polarity and gain experiment and the ECE 313 packet probabilities.

```sh
python -B -m courseflow build examples/pilots/ece210 ../sensor --strict
python -B -m courseflow build examples/pilots/ece313 ../lamps --strict
python -B tools/pilot_check.py ../sensor ../lamps
python -B examples/ece210/source/browser_test.py
python -B examples/ece313/source/browser_test.py
```

Check the [engineering layout](format.md#engineering-layout) in the pilots and compare it with the complete courses. Open **Prelecture**, **Checkpoint** and **Homework** from the outline. In the sensor example, choose **Unit 2 → Prelecture → Notes** and scroll to **Sensor range at fixed gain**. The lamp example has no notes, so its lesson bar should omit that link.

The pilot script accepts `--engine firefox` or `--engine webkit`. The complete editions use `--browser` and accept `--fallback` when testing the transcript in a browser without H.264 playback.

Use the voiced edition for final acceptance. Build from a [reading pack or local speech model](narration.md). Repeat the following with `--engine firefox` and `--engine webkit`.

```sh
python -B tools/browser_check.py ../basin --engine chromium
python -B tools/browser_check.py ../basin --engine chromium --http
python -B tools/learner_check.py ../basin --engine chromium
```

The layout sweep accepts other courses. It measures six viewport sizes and inspects the positions of labels after timed actions settle. It checks caption clearance, board shape, overflow and menu selection. The walkthrough uses the demo's IDs and known answers. Adapt the scripted path for your own content. Both scripts use isolated headless contexts and block requests outside the site. They take no screenshots or recordings.

| Case | What to inspect |
|---|---|
| Water clock | Stop on the prediction. Seek forward and back through a reveal. Try a transcript jump while playing and while paused. Change speed and captions. |
| Valve change | Compare the level on each side of the join. Check the grouped subtraction, clock origin, slope and units. Make a sketch and reload. |
| Inspections | Try just before, on and just after an observation. Use a shared assignment link. Check that optional help returns to a saved draft. |
| Calibration | Compare two compatible rates on the test stand. Reverse an endpoint, submit, repair it and inspect the previous attempt. Check a departure between scheduled times. |
| Accessibility | Use keyboard navigation and reduced motion. Check zoom, a narrow screen, a two-line caption, chart values, the printed lesson, written alternatives and storage failure. |

Inspect focus, color contrast, spoken and printed notation, pronunciation, audio quality and the meaning of intermediate drawings. Position tests cannot determine whether a diagram misleads. Ask a fresh learner to solve the last question without your help. Record any unexpected reasoning separately from software defects.

## Reproduce from a new subject

```sh
python -B tools/clean_course.py
python -B tools/clean_course.py ../source.zip --keep ../independent
python -B tools/clean_course.py ../source.zip --voice ../course-assets
```

The first command needs only the checkout. The others accept a **trusted local source archive** from the step below. A disposable workspace with an empty home runs the CLI under isolated Python. A Python audit hook rejects socket operations in the build subprocesses. The audit hook checks dependencies. Only run trusted code. The ordinary test also disables installed site packages. The voiced variant needs the speech dependencies and verified assets. Use `--python` with an absolute interpreter path to check a different Python installation.

The test writes new source files and a fresh signal-chain course without copying the example activities. It indexes, selects, converts a CSV, checks coverage, builds twice, audits and packs. A private canary must stay out of the packet and site. The second build must write zero changed payload files.

## Test scale and reuse

```sh
python -B tools/source_scale.py --files 1000 --rows 151
python -B tools/scale.py --units 1000 --problems 16 --compare
```

The source test creates 1,001 fictional documents including a duplicate. It verifies bounded selection, stable source IDs and re-extraction of only the changed file. The production test creates 3,000 activities with 36,000 response fields. It checks a cold build, an unchanged build, a single hint edit and an independent build of the edited course. The inventory after that edit must match the independent build. The fixtures use temporary disk space. They make no model calls. Use smaller counts for a quick check.

## Review a local release

```sh
python -B tools/release.py --strict
python -B tools/release.py --strict --source-zip ../source.zip
python -B tools/release.py --verify ../source.zip
python -B -m courseflow check ../basin
python -B -m courseflow pack ../basin ../demo.zip
```

1. Read the [privacy and license review](rights.md). Review all changes, including examples, comments, IDs, file paths and permissions to distribute. Keep private records, new build output, models and credentials outside the checkout.
2. Maintain explicit entries for reviewed files in [the root list](../.gitignore) and for the two complete web editions in [the course list](../examples/.gitignore). The source ZIP includes both editions. The packer checks text and local documentation links. It checks the complete course and README preview directories against their approved digests and verifies the landing page preview PNG by its exact path and SHA-256. It normalizes ZIP metadata and verifies each member after writing. Strict mode flags unlisted workspace files, including build and interpreter caches. Run it in a clean checkout. Generate wheels in a disposable copy.
3. Keep the source archive separate from the optional synthetic reading pack and the playable site. Inspect every archive, including licenses, metadata and visible content. A real course site or reading pack may contain protected material even when the source toolkit is safe to distribute.
4. Test from the archive on a fresh path. Compare an offline `--takes` build to the approved site. Check the package hashes again after moving them. The commands here perform no publication.

The [root attributes](../.gitattributes) keep toolkit text in LF format across platforms. The [edition rules](../examples/.gitattributes) preserve each reviewed file byte for byte. The Python wheel and source distribution contain the CLI, player and small built-in templates. Use the complete repository ZIP or a clone for the engineering examples and checkout tests.
