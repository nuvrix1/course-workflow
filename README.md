# Course Workflow

Build offline web courses with animated diagrams, timed captions, transcripts and interactive practice. Print assignments with or without worked solutions.

**[Study ECE 210](https://nuvrix1.github.io/course-workflow/ece210/)** · [Study ECE 313](https://nuvrix1.github.io/course-workflow/ece313/) · [Edit a lesson](#build-the-ece-210-pilot) · [Download the toolkit](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/course-workflow.zip)

The courses are **independently authored study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC)**. They have no official university affiliation or endorsement.

## Start with ECE 210

**Why does a meter read 1 V on a 2 V sensor?** The meter and sensor each have 10 kΩ of resistance, so they split the voltage evenly. A voltage follower restores the 2 V reading if the amplifier can supply 0.2 mA.

<p><a href="https://nuvrix1.github.io/course-workflow/#follower">
  <picture>
    <source media="(prefers-reduced-motion: no-preference)" srcset="docs/previews/ece210-follower-motion.webp">
    <img src="docs/previews/ece210-follower.webp" width="720" alt="A 10 kΩ meter reads 1 V directly across the sensor and 2 V through an ideal voltage follower.">
  </picture>
</a></p>

[Play the animation](https://nuvrix1.github.io/course-workflow/#follower) · [Open the sensor pilot](https://nuvrix1.github.io/course-workflow/pilots/ece210/) · [View the lesson source](examples/pilots/ece210/activities/meter.json)

The **pilot** is a short, editable course. In [Unit 1](https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/meter.html#slide-sensor), select **Pause after each idea** to predict the reading before the calculation appears.

In the [Unit 2 experiment](https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/gain-notes.html#slide-range), move **Ground resistor** from 2 to 4 kΩ. How far can you raise the sensor voltage before the amplifier reaches its current limit?

<details>
<summary>Preview the Unit 2 player</summary>

<a href="https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/gain.html#slide-divider">
  <img src="docs/previews/ece210-pilot.webp" width="800" alt="The Unit 2 prelecture pauses on a 0.5 V input and a 6 kΩ and 2 kΩ feedback divider. The caption asks whether the output will rise or fall.">
</a>

[Play the gain lesson](https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/gain.html#slide-divider) · [View the feedback diagram source](examples/pilots/ece210/activities/gain.json)

</details>

## Build the ECE 210 pilot

Use Python 3.10 or newer with SQLite. Run the commands from the checkout or extracted [source ZIP](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/course-workflow.zip), in the folder containing `courseflow/` and `examples/`. The silent pilot needs no extra packages.

**Copy the pilot** into a new folder outside the checkout.

```sh
python -B -m courseflow init ../meter-lab --template ece210
```

**Change a hint.** In `../meter-lab/activities/check.json`, replace the first [`hint`](examples/pilots/ece210/activities/check.json) value with the text below. Keep the quotation marks around the value.

> Both resistors carry the same current. Which has the larger voltage drop?

**Build and check your copy.** Run these commands again after each edit.

```sh
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html` and choose **Unit 1 → Checkpoint**. This time the sensor is 4 V and the resistances are unequal. Try **2 V** on the first question, select **Submit**, then open **Hint**. Your new hint appears above the feedback for that answer.

<img src="docs/previews/ece210-hint.webp" width="620" alt="The edited hint links to Voltage across the meter. Feedback explains that an equal voltage split requires equal resistances.">

Follow **Voltage across the meter** to revisit the divider calculation. Choose **Return to question** to try again. For a second edit, [change the current limit and test the new answer](examples/README.md#make-one-edit-and-check-its-effect).

For consistent saved progress, run `python -B -m courseflow serve ../meter-site` and use [the local pilot](http://127.0.0.1:8000/) in the same browser profile. Stop the server with Ctrl+C.

## Explore the complete courses

Choose **Prelecture**, **Checkpoint** or **Homework** from a unit outline. To study offline, extract a course ZIP into its own folder and open `index.html` in a browser. Both courses use silent animations with captions and transcripts.

**[ECE 210 · Circuits and Signals](https://nuvrix1.github.io/course-workflow/ece210/)**

[Study the voltage follower in Unit 3](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5) · [Course guide](examples/ece210/README.md) · [Download ECE 210](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece210-course.zip)

**[ECE 313 · Probability with Engineering Applications](https://nuvrix1.github.io/course-workflow/ece313/)**

[Try the lamp pilot](https://nuvrix1.github.io/course-workflow/pilots/ece313/) · [Course guide](examples/ece313/README.md) · [Download ECE 313](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece313-course.zip)

In [ECE 313 Unit 6](https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7), move the normal cutoff from −1 to 1. The shaded area grows while the probability **above** the cutoff falls from about 84% to 16%. Where are the two probabilities equal?

<p><a href="https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7">
  <picture>
    <source media="(prefers-reduced-motion: no-preference)" srcset="docs/previews/ece313-normal-motion.webp">
    <img src="docs/previews/ece313-normal.webp" width="580" alt="At a cutoff of 1, the standard normal calculator shows 84.13% to the left and 15.87% in the upper tail.">
  </picture>
</a></p>

The [v1.2.0 downloads](https://github.com/nuvrix1/course-workflow/releases/tag/v1.2.0) include both pilots as standalone ZIPs. The CLI builds the [sensor](examples/pilots/ece210/) and [lamp](examples/pilots/ece313/) pilots. Each complete course has its own page builder.

## Try the narration demo

The fictional **Lantern Basin** course follows a ferry crew using a water clock. Adjust two valves and decide whether the ferry can leave on time. Start with the silent version.

```sh
python -B -m courseflow demo ../basin
python -B -m courseflow check ../basin
python -B -m courseflow serve ../basin
```

<details>
<summary>Build the spoken edition of Lantern Basin</summary>

If you already have a demo site ZIP, extract it and open `index.html`. With a demo readings ZIP, rebuild offline using `python -B -m courseflow demo ../basin --takes ../demo-readings.zip --strict`.

To build from source, install the optional voice dependencies and public assets once.

```sh
python -m venv ../course-env
. ../course-env/bin/activate
python -m pip install -r requirements-voice.txt
python -B -m courseflow assets ../course-assets
python -B -m courseflow demo ../basin --voice ../course-assets --font ../course-assets --strict
```

Use a recent 64-bit Python with CPU wheels, preferably 3.11–3.13. On Windows use the environment's Python executable directly. The asset command downloads about 330 MB of public files, checks pinned hashes and sends no course text. Builds and playback stay local. See [narration](docs/narration.md) for the voice design, pronunciation and timing checks.

</details>

## Make your course

To adapt the [ECE 313 lamp pilot](examples/pilots/ece313/), run `python -B -m courseflow init ../lamp-lab --template ece313` from the checkout. For a fresh project, start with the default template.

```sh
python -B -m courseflow init ../workshop
python -B -m courseflow route ../workshop corners --details
python -B -m courseflow build ../workshop ../site
```

Edit the [starter catalog](courseflow/examples/starter/course.json) in `../workshop/course.json` and replace the activities in `../workshop/activities/`. Give each project a distinct course ID. When adapting a pilot, update `title`, `studyNotice` and `disclaimer` for your audience. Describe your changes in `contentNotice` and keep the original credits.

To start from Lantern Basin, pass `--template demo` to `init`. For an [editable spreadsheet course](docs/spreadsheets.md), use `--template workbook`. A [short board](templates/board.json) pairs visible lines with trigger words. A [spreadsheet](templates/exercises.csv) groups fields into multipart tasks. The [installed CLI](docs/production.md#installing-the-command) can build an existing project.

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

## Credits and reuse

The README previews adapt [ECE 210](examples/ece210/README.md) by Circuits and Signals contributors and [ECE 313](examples/ece313/README.md) by Engineering Probability contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The previews use cropped screenshots, shortened animations and an example hint edit.

The [MIT license](LICENSE) covers the toolkit, fictional examples and documentation text. The engineering courses use MIT for software, CC BY 4.0 for original teaching materials and SIL OFL 1.1 for the bundled Nunito font. See [credits and reuse](docs/rights.md#engineering-courses) before adapting them.

If you keep local work under `examples/` in an older checkout, move it outside the checkout before updating. Git can overwrite ignored files that now have tracked names.

See [Contributing](CONTRIBUTING.md) for review, testing and packaging conventions.
