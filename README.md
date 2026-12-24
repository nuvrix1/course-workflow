# Course Workflow

Build offline web courses with animated lessons, interactive practice and optional narration. Write a lesson once to produce a timed board, captions, a transcript and printable sheets.

The engineering courses are **independently authored study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC)**. They have no official university affiliation or endorsement.

[Open the study site](https://nuvrix1.github.io/course-workflow/) · [Study ECE 210](https://nuvrix1.github.io/course-workflow/ece210/) · [Study ECE 313](https://nuvrix1.github.io/course-workflow/ece313/)

## Start with ECE 210

A 2 V sensor reads just 1 V when you connect a meter. A voltage follower restores the reading. What happens if the amplifier cannot supply the meter current?

| ECE 210 · Measuring a sensor | Try the sensor example |
|---|---|
| ![A voltage follower connects the sensor to a 10 kΩ meter. The amplifier supplies the meter current.](examples/ece210/assets/boards/u03-summary-end.webp) | **[Try the sensor example online](https://nuvrix1.github.io/course-workflow/pilots/ece210/)**. Watch the meter reading change in **Unit 1 → Prelecture**. Open **Unit 2 → Prelecture → Notes** and scroll to **Sensor range at fixed gain** to experiment with the feedback resistors. To adapt the lesson, [build the pilot](#build-the-ece-210-pilot) and [change the current limit](examples/README.md#make-one-edit-and-check-its-effect). |

The figure comes from [Circuits and Signals, Unit 3](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5) by Circuits and Signals contributors, [CC BY 4.0](examples/ece210/LICENSE-content.txt).

## Explore the complete courses

[Download the current source](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip) and extract the ZIP. For offline study, open `examples/ece210/index.html` or `examples/ece313/index.html` in a browser. No installation is needed.

In the complete courses and the short examples, choose **Prelecture**, **Checkpoint** or **Homework** from the unit outline. Use the lesson bar to switch activities or open **Notes** where available.

| Course guide | Try a lesson online | Editable example |
|---|---|---|
| **[ECE 210 · Circuits and Signals](examples/ece210/README.md)** | [How a meter changes the circuit](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5) | [Sensor example source](examples/pilots/ece210/) |
| [ECE 313 · Probability with Engineering Applications](examples/ece313/README.md) | [What a display hides](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#slide-spaces) | [Lamp example source](examples/pilots/ece313/) · [Try online](https://nuvrix1.github.io/course-workflow/pilots/ece313/) |

The short examples are called **pilots**. The [authoring guide](examples/README.md) shows how to edit and build them with Course Workflow. Each complete course has its own page builder.

The v1.1.0 ZIPs use the earlier player. Download the [courses and toolkit](https://github.com/nuvrix1/course-workflow/releases/download/v1.1.0/course-workflow.zip) or a standalone [sensor](https://github.com/nuvrix1/course-workflow/releases/download/v1.1.0/ece210-pilot.zip) or [lamp](https://github.com/nuvrix1/course-workflow/releases/download/v1.1.0/ece313-pilot.zip) example. To play a standalone example, extract its ZIP and open `index.html`.

## Build the ECE 210 pilot

Use Python 3.10 or newer with its standard SQLite module. Run these commands from the current checkout or extracted source folder, where `courseflow/` and `examples/` sit side by side. Keep work and output folders outside it.

```sh
python -B -m courseflow build examples/pilots/ece210 ../sensor --strict
python -B -m courseflow check ../sensor
python -B -m courseflow serve ../sensor
```

Open [the local pilot](http://127.0.0.1:8000/) or the generated `../sensor/index.html`. For consistent saved progress, return to the same address in the same browser profile. Stop the server with Ctrl+C. The silent build needs no external packages or accounts.

To [adapt the sensor example](examples/README.md#make-one-edit-and-check-its-effect), run `python -B -m courseflow init ../meter-lab --template ece210` from the same folder. Use `--template ece313` with a different destination for the lamp example. In your copy of `course.json`, adapt `title`, `studyNotice` and `disclaimer` for your audience. Describe your changes in `contentNotice` and keep the original credits.

If you keep local work under `examples/` in an older checkout, move it outside the checkout before updating. Git can overwrite ignored files that now have tracked names.

## Try the narration demo

The fictional **Lantern Basin** course follows a ferry crew using a water clock. Predict a signal, adjust two valves, interpret a graph and decide whether a departure can be guaranteed. Use this demo to try optional speech, a second derivation and an interactive test stand.

```sh
python -B -m courseflow demo ../basin
python -B -m courseflow check ../basin
python -B -m courseflow serve ../basin
```

The commands above make a silent rehearsal with a playable clock, animated boards, timed captions and every exercise. For the **spoken edition** of Lantern Basin, use one of these routes. The demo and reading ZIPs are separate build products. The repository contains the source.

| What you have | How to play or build |
|---|---|
| A generated demo site ZIP | Extract it and open `index.html`. No installation is needed. |
| The optional demo readings ZIP | Run `python -B -m courseflow demo ../basin --takes ../demo-readings.zip --strict` to rebuild the voiced site offline with standard Python. |
| The source alone | Install the optional voice dependencies and public assets once, then build locally as shown below. |

```sh
python -m venv ../course-env
. ../course-env/bin/activate
python -m pip install -r requirements-voice.txt
python -B -m courseflow assets ../course-assets
python -B -m courseflow demo ../basin --voice ../course-assets --font ../course-assets --strict
```

Use a recent 64-bit Python with CPU wheels, preferably 3.11–3.13. On Windows use the environment's Python executable directly. The asset command downloads about 330 MB of public files, checks pinned hashes and sends no course text. Builds and playback stay local. See [narration](docs/narration.md) for the voice design, pronunciation and timing checks. The optional [installed CLI](docs/production.md#installing-the-command) exposes the same commands as `python -m courseflow`.

## Make your course

```sh
python -B -m courseflow init ../workshop
python -B -m courseflow route ../workshop corners --details
python -B -m courseflow build ../workshop ../site
```

Edit the [starter catalog](courseflow/examples/starter/course.json) in your copy at `../workshop/course.json`. Replace the activities in `../workshop/activities/` with your own pilot. Give the project a distinct course ID before using it with learners. For Lantern Basin, pass `--template demo` to init. For an [editable spreadsheet course](docs/spreadsheets.md), use `--template workbook`. A [short board](templates/board.json) needs only spoken ideas, visible lines and their trigger words. A [spreadsheet](templates/exercises.csv) groups fields into multi-part tasks.

To use the pilots’ [engineering layout](docs/format.md#engineering-layout), add `"layout": "engineering"` alongside the course title in `course.json` and rebuild. Omit `layout` to keep the default outline.

| Goal | Guide |
|---|---|
| Index a source folder, prepare a small writing packet and check coverage | [Production workflow](docs/production.md) |
| Design a prediction, address a mistake and test transfer | [Teaching playbook](docs/teaching.md) and [unit brief](convert-course/assets/unit-brief.md) |
| Write narration, triggers and assignments in CSV | [Spreadsheet workshop](docs/spreadsheets.md) |
| Author diagrams, plots, notes, questions and grading | [Format reference](docs/format.md) |
| Review pacing, speech and the finished build | [Narration](docs/narration.md) and [verification](docs/verification.md) |
| Keep inputs local and understand redistribution terms | [Privacy and licenses](docs/rights.md) |
| Work with an optional coding assistant | [Conversion skill](convert-course/SKILL.md) |

## What learners get

Optional practice stays off the required route. The lesson menu links to each slide or numbered part. Learners can seek by idea, change speed, pause after a thought or return from a hint to the same draft. Submission tabs preserve earlier attempts. Arithmetic, choices, multi-select and short answers are checked locally. Written work and sketches get comparison criteria.

The site is designed for study and practice. All keys and solutions travel with the static files. Use a separate trusted assessment system for consequential scores. There is no server-side gradebook or account sync. Review rights, answer keys, spoken notation and accessibility before distribution.

The [MIT license](LICENSE) covers the toolkit, fictional examples and documentation. The engineering courses use MIT for software, CC BY 4.0 for original teaching materials and SIL OFL 1.1 for the bundled Nunito font. See [credits and reuse](docs/rights.md#engineering-courses) before adapting them.

See [Contributing](CONTRIBUTING.md) for review, testing and packaging conventions.
