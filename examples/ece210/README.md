# ECE 210 · Circuits and Signals

This is an independently authored study resource for ECE 210 at the University of Illinois Urbana-Champaign (UIUC). It has no official university affiliation or endorsement.

Follow a circuit from its terminal voltages to its frequency response, then use Fourier and Laplace transforms to predict what a system will do to an input.

**[Open ECE 210 online](https://nuvrix1.github.io/course-workflow/ece210/)** · [Try the sensor example](https://nuvrix1.github.io/course-workflow/pilots/ece210/)

To study offline, [download the courses and toolkit](https://github.com/nuvrix1/course-workflow/releases/download/v1.1.0/course-workflow.zip), extract the ZIP and open `examples/ece210/index.html` in a browser with JavaScript enabled. No account or installation is needed.

## Try a lesson

These links open the study site. In the offline edition, choose a unit and use the links above the lesson to switch activities.

- **Unit 3** · A 2 V sensor reads only 1 V when a meter is connected. In **Prelecture**, watch [the voltage follower](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5). Predict the buffered reading in [Checkpoint](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#check-1), then [design a feedback divider](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#challenge) in **Homework** to increase the reading.
- **Unit 11** · In **Notes**, move the window end from 2 s to 4 s in [the convolution diagram](https://nuvrix1.github.io/course-workflow/ece210/pages/u11.html#topic-1). Find the instant the signed areas cancel. In **Homework → Guided Practice**, [replace the rectangle with a ramp](https://nuvrix1.github.io/course-workflow/ece210/pages/u11.html#guided).
- **Unit 14** · In **Notes**, move the gain across the stability boundary in [the feedback diagram](https://nuvrix1.github.io/course-workflow/ece210/pages/u14.html#topic-3). Compare the pole position with the time response.

## Navigate a unit

Expand a section, select a unit and choose **Prelecture**, **Checkpoint** or **Homework**. Open **Notes** from the top of any activity. Use the links above the lesson to switch activities. The arrow beside them opens the full unit list. On a phone, **Menu** opens the slides or problems for the current activity.

| Activity | What you can do |
| --- | --- |
| Prelecture | Watch a silent animation. Select **Pause after each idea** to predict the next step. |
| Checkpoint | Test your reasoning. Choose a previous submission to review its feedback. |
| Homework | Try the challenge on your own. For help, watch the **Worked Example** or follow **Guided Practice**. |
| Notes | Follow the equations and test your predictions with interactive diagrams. |

Open **Hint** and follow a timestamp to review a step, then choose **Return to question**. All answer checks run in the browser. Answers and explanations are readable in the source, so use the questions for practice.

Each animation has a transcript with equations and timestamps. Select a timestamp to revisit a step. If your browser cannot play H.264 video, follow the transcript.

With focus on the video, press Space to play or pause, the left and right arrows to seek five seconds, C for captions and F for fullscreen where supported. Open the speed or caption menu with the arrow keys. Select an exercise diagram to enlarge it and press Escape to close it.

**Print Assignment View** includes the entire activity. **Worksheet** prints the challenge alone. Check **Include answers** to add the worked answer key. Personal responses and reasoning are excluded from the print view.

## Save progress on this device

The site stores answers, up to 20 attempts per question, optional notes, playback preferences and the last visited topic in browser storage. Anyone with access to the same browser profile may see this work. The course has no analytics or external runtime services.

If the browser blocks storage, you can still follow a timed hint within the unit and return to your draft. Copy your work before leaving or reloading the page. If you edit the same answer in two tabs, the browser keeps the most recently saved draft.

Browser rules for local files differ. For consistent progress between pages, run the local server from `examples/ece210/` with Python 3.11 or later.

```sh
python3 -B serve.py
```

Open the address it prints. The server listens on loopback and uses port 8776 when available. Return to the same address, port and browser profile to access your saved work. Stop the server with Ctrl+C.

## Adapt the course

For a first edit, [change the current limit](../README.md#make-one-edit-and-check-its-effect) in the [sensor example](../pilots/ece210/). This short course, or pilot, uses Course Workflow.

The complete course has its own page builder. Copy `examples/ece210/` outside the checkout, edit the source in that copy and regenerate the pages.

| To change | Edit |
| --- | --- |
| Lesson order, notes, choices, feedback, correct values and review links | [source/units.json](source/units.json) |
| Equations in notes | [source/equations.json](source/equations.json) |
| Board text, drawings and caption timing | [Board rendering guide](source/boards/README.md) |
| Question diagrams | [checkpoint_art.py](source/checkpoint_art.py), [practice_art.py](source/practice_art.py), [question_art.py](source/question_art.py) |
| Interactive diagrams | [demonstrations.js](assets/demonstrations.js), [signals.js](assets/signals.js), [viz.js](assets/viz.js) |
| Page layout and navigation | [reader.js](assets/reader.js), [course.css](assets/course.css), [build.cjs](source/build.cjs) |
| Playback controls and captions | [player.js](assets/player.js), [player.css](assets/player.css) |
| Thumbnails and printable board images | [posters.py](source/posters.py) |
| Exercise markup, feedback and print layout | [questions.cjs](source/questions.cjs), [practice.js](assets/practice.js), [practice.css](assets/practice.css) |

A choice answer is a zero-based index. A numerical answer uses the displayed unit and accepts arithmetic such as `3/4`, `sqrt(2)` and `pi/6`. The default absolute tolerance is the greater of 0.001 and 0.5% of the target magnitude. An explicit `tolerance` overrides it. Review links pick a named cue so they can move with the lesson timing.

Use [Unit 3](source/units.json) as an example of feedback before the solution. Set `retry` to a question that helps a learner check their reasoning. In `mistakes`, pair a specific wrong `value` with its own `prompt`. A choice matches its index exactly. Numeric mistakes use the question’s tolerance. Keep the complete calculation in `feedback` for the worked solution. Each challenge’s `review` names a slide and cue in that unit.

With Node.js 22.12+ and Python 3.11+, run these commands from the copied course folder containing `source/` and `serve.py`. The first command installs the pinned page builder dependencies from npm. KaTeX generates native MathML during the build.

```sh
npm --prefix source ci --ignore-scripts
python3 -B source/checkpoint_art.py
python3 -B source/practice_art.py
python3 -B source/question_art.py
npm --prefix source run build
npm --prefix source test
python3 -B source/check.py
```

The checker validates links, captions, answer values, exercise counts, board images and diagram references. Add `--media` to also verify silent video streams and durations with FFprobe. For the optional browser tests, install Playwright in a separate development environment.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium firefox
python3 -B source/browser_test.py
python3 -B source/browser_test.py --browser firefox
```

Tests use fresh browser contexts and exercise both local files and HTTP. For a browser build without H.264 support, use `--fallback` to check the transcript instead.

## Reuse and credit

- The original software, including the website code, generators and tests, uses the [MIT license](LICENSE).
- The bundled Latin variable font is Nunito by the Nunito Project Authors, distributed under the [SIL Open Font License 1.1](assets/nunito-OFL.txt). The font and its license are from [@fontsource-variable/nunito 5.3.1](https://www.npmjs.com/package/@fontsource-variable/nunito/v/5.3.1). The browser loads the font locally.
- The original teaching materials, including the lesson text, exercise content, illustrations, animations, captions and their editable data, use [Creative Commons Attribution 4.0 International](LICENSE-content.txt). These terms also apply to the respective parts of the generated pages. When sharing or adapting the materials, credit **Circuits and Signals contributors**, link to the source you used and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), retain applicable notices and identify changes.
- The development tools are installed separately and retain their own licenses. No access credentials, voice model, training recordings or third-party course archives are required.

Contributions should contain material you have the right to share under the relevant license. For a correction, identify the unit and slide, describe the issue, and include a calculation or a small example that demonstrates it.
