<p align="center">
  <a href="https://nuvrix1.github.io/course-workflow/">
    <img src="docs/previews/gpt-dragon.webp" width="180" alt="GPT, a white dragon girl with lavender wings and a little blue companion">
  </a>
  <br>
  <em>“I’m the dragon. <strong>GPT is the GOAT.</strong>”</em>
</p>

<h1 align="center">Course Workflow</h1>

<p align="center">
  Study circuits and probability in your browser, or build an offline course of your own.
</p>

<p align="center">
  <strong><a href="https://nuvrix1.github.io/course-workflow/ece210/">Study ECE 210</a></strong> ·
  <strong><a href="https://nuvrix1.github.io/course-workflow/ece313/">Study ECE 313</a></strong> ·
  <a href="#build-the-ece-210-pilot">Edit a lesson</a> ·
  <a href="https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip">Download the toolkit</a>
</p>

## Try a lesson

<table>
  <thead>
    <tr>
      <th width="50%">ECE 210 · Circuits and Signals</th>
      <th width="50%">ECE 313 · Probability with Engineering Applications</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Why does a meter read <strong>1 V</strong> on a <strong>2 V</strong> sensor?</td>
      <td>Where should you put the cutoff to split the probability in half?</td>
    </tr>
    <tr>
      <td align="center">
        <a href="https://nuvrix1.github.io/course-workflow/#follower">
          <picture>
            <source media="(prefers-reduced-motion: no-preference)" srcset="docs/previews/ece210-follower-motion.webp">
            <img src="docs/previews/ece210-follower.webp" width="400" alt="The 10 kΩ meter reads 1 V directly across the sensor and 2 V through a voltage follower.">
          </picture>
        </a>
      </td>
      <td align="center">
        <a href="https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7">
          <picture>
            <source media="(prefers-reduced-motion: no-preference)" srcset="docs/previews/ece313-normal-motion.webp">
            <img src="docs/previews/ece313-normal.webp" width="300" alt="At a cutoff of 1, the normal curve has 84.13% of its area on the left and 15.87% in the upper tail.">
          </picture>
        </a>
      </td>
    </tr>
    <tr>
      <td><a href="https://nuvrix1.github.io/course-workflow/#follower">Play the 20-second demo</a>, then <a href="https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5">trace the current in Unit 3</a>.</td>
      <td><a href="https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7">Move the cutoff in Unit 6</a> from −1 to 1. Watch <strong>Upper tail</strong> as the shaded area grows.</td>
    </tr>
    <tr>
      <td><a href="examples/ece210/README.md">Course guide</a> · <a href="https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece210-course.zip">Download 14 units (ZIP)</a></td>
      <td><a href="examples/ece313/README.md">Course guide</a> · <a href="https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece313-course.zip">Download 11 units (ZIP)</a></td>
    </tr>
  </tbody>
</table>

**Studying offline?** Extract either course ZIP and open `index.html`. Each unit starts with a silent, captioned **Prelecture**. Try a **Checkpoint**, follow a timed **Hint** back to the diagram, then tackle **Homework**. Use **Notes** for formulas and experiments.

Your browser keeps your work on this device. The files include answer keys, so use the questions for practice. We independently authored these study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC). They have no official university affiliation or endorsement.

## Build the ECE 210 pilot

A **pilot** is a short course you can edit. Start with the [sensor pilot](https://nuvrix1.github.io/course-workflow/pilots/ece210/). You’ll change the hint a learner sees when they assume two unequal resistors split the voltage evenly.

Use Python 3.10 or newer with SQLite. The silent pilot needs no extra packages. Run all commands from the folder containing `courseflow/` and `examples/` in your checkout or the extracted [source ZIP](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip).

**1. Copy the pilot** into a new folder next to the checkout.

```sh
python -B -m courseflow init ../meter-lab --template ece210
```

**2. Change one hint.** Open `../meter-lab/activities/check.json`. Replace the first [`hint` value](examples/pilots/ece210/activities/check.json) with this question, keeping the quotation marks.

> Both resistors carry the same current. Which has the larger voltage drop?

**3. Build and check your copy.** Repeat these commands after each edit.

```sh
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

**4. Try a wrong answer.** Open `../meter-site/index.html` and choose **Unit 1 → Checkpoint**. Enter **2 V** for the 4 V sensor, select **Submit**, then open **Hint**. Look for your question above the feedback.

<details>
<summary>Compare your hint with the expected result</summary>

<img src="docs/previews/ece210-hint.webp" width="580" alt="The edited hint appears above the first submission. Feedback explains that an equal split requires equal resistances.">

Follow **Voltage across the meter**, then choose **Return to question**. Your 2 V draft should be there. Try **1 V** and compare the two submissions.

</details>

<details>
<summary>Explore the feedback diagram in Unit 2</summary>

<a href="https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/gain.html#slide-divider">
  <img src="docs/previews/ece210-pilot.webp" width="680" alt="The prelecture pauses on a 0.5 V input with a 6 kΩ and 2 kΩ divider. The caption asks whether the output will rise or fall.">
</a>

In the [gain experiment](https://nuvrix1.github.io/course-workflow/pilots/ece210/pages/gain-notes.html#slide-range), double **Ground resistor** from 2 to 4 kΩ. How far can you raise the input before the amplifier reaches its current limit? Compare the [diagram source](examples/pilots/ece210/activities/gain.json) with the [sensor lesson](examples/pilots/ece210/activities/meter.json).

</details>

To keep progress across pages, run `python -B -m courseflow serve ../meter-site` and use [the local site](http://127.0.0.1:8000/) in the same browser profile. Stop the server with Ctrl+C.

## Make your course

| I want to… | Start here |
| --- | --- |
| Edit the sensor problem and test the new answer | [Change the current limit](examples/README.md#make-one-edit-and-check-its-effect) |
| Teach probability with two lamps | [Try the lamp pilot](https://nuvrix1.github.io/course-workflow/pilots/ece313/) and [build it](examples/README.md#ece-313--which-outcomes-share-a-reading) |
| Plan a unit around a common mistake | [Teaching playbook](docs/teaching.md) and [unit brief](convert-course/assets/unit-brief.md) |
| Write lessons and practice in a spreadsheet | [Spreadsheet workshop](docs/spreadsheets.md) |
| Add a diagram, timed caption or answer check | [Format reference](docs/format.md) and [sample board](templates/board.json) |
| Turn a folder of source material into a course | [Production guide](docs/production.md) and [optional assistant skill](convert-course/SKILL.md) |
| Check playback, saved drafts and printable worksheets | [Verification guide](docs/verification.md) |

<details>
<summary>Start from the starter project or another template</summary>

```sh
python -B -m courseflow init ../workshop
python -B -m courseflow route ../workshop corners --details
python -B -m courseflow build ../workshop ../site
```

Edit `../workshop/course.json` and the files in `../workshop/activities/`. Set a unique course ID to keep saved answers separate. Add `"layout": "engineering"` to use the [engineering outline](docs/format.md#engineering-layout).

For a different starting point, add `--template ece313`, `--template workbook` or `--template demo` to the first command. When adapting a pilot, update `title`, `studyNotice` and `disclaimer`, describe your changes in `contentNotice` and retain the credits.

The CLI builds the pilots. The full [ECE 210](examples/ece210/README.md) and [ECE 313](examples/ece313/README.md) courses each have a separate page builder.

</details>

<details>
<summary>Try the Lantern Basin narration demo</summary>

Adjust two valves on a water clock. Can the ferry leave on time? Try the silent course first.

```sh
python -B -m courseflow demo ../basin
python -B -m courseflow check ../basin
python -B -m courseflow serve ../basin
```

For a spoken version, follow the [voice setup guide](docs/narration.md#set-up-the-voice) to install the optional requirements and download the assets. If you saved them in `../assets`, run this command.

```sh
python -B -m courseflow demo ../basin --voice ../assets --font ../assets --strict
```

With an existing readings ZIP, use `python -B -m courseflow demo ../basin --takes ../demo-readings.zip --strict` to rebuild offline.

</details>

## Credits and reuse

The [MIT license](LICENSE) covers the toolkit and documentation text. The [mascot artwork](docs/rights.md#readme-mascot) has separate terms for noncommercial use.

The engineering courses use MIT for software, CC BY 4.0 for original teaching materials and SIL OFL 1.1 for Nunito. The lesson previews adapt [ECE 210](examples/ece210/README.md) by Circuits and Signals contributors and [ECE 313](examples/ece313/README.md) by Engineering Probability contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We cropped screenshots, shortened animations and edited one hint.

Keep personal projects outside the checkout. Updating an older checkout can overwrite ignored files under `examples/` if their names now match tracked files.

[Privacy and licenses](docs/rights.md) · [Contributing](CONTRIBUTING.md) · [Versioned downloads](https://github.com/nuvrix1/course-workflow/releases/tag/v1.2.0)
