# ECE 313 · Probability with Engineering Applications

This is an independently authored study resource for ECE 313 at the University of Illinois Urbana-Champaign (UIUC). It has no official university affiliation or endorsement.

Predict what a sensor will report, test your reasoning against a diagram and use the same probability model to make an engineering decision. Start with counting and conditioning, then explore inference, continuous distributions, joint laws, estimation and large samples.

**[Open ECE 313 online](https://nuvrix1.github.io/course-workflow/ece313/)** · [Try the lamp example](https://nuvrix1.github.io/course-workflow/pilots/ece313/)

To study offline, [download the courses and toolkit](https://github.com/nuvrix1/course-workflow/releases/download/v1.1.0/course-workflow.zip), extract the ZIP and open `examples/ece313/index.html` in a browser with JavaScript enabled. No account or installation is needed.

## Try a lesson

These links open the study site. In the offline edition, choose a unit and use the links above the lesson to switch activities.

- **Unit 1** · In **Prelecture**, watch [What can the display hide?](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#slide-spaces) Count the lamp patterns behind each meter reading, then [predict the color on a different meter](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#check-1) in **Checkpoint**.
- **Unit 6** · In **Notes**, [explore a Gaussian sensor](https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7). Move the cutoff to 1.5 standard deviations above the mean. Compare the shaded area with the upper-tail probability. For the inverse lookup, enter a probability in **Cumulative** or **Upper tail** and read the cutoff. The slider moves in hundredths. The numeric fields retain finer precision.
- **Unit 9** · In **Prelecture**, [slice a joint density](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#slide-split). Decide which side carries more probability when the height changes at a diagonal. [Move the slice](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#slide-q-split), then [share a transmit window](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#challenge) in **Homework**.
- **Unit 11** · In **Notes**, [predict a measurement](https://nuvrix1.github.io/course-workflow/ece313/pages/u11.html#topic-5). Change the correlation and see how the conditional mean and variance respond. In **Homework**, [try correcting a shared timing error](https://nuvrix1.github.io/course-workflow/ece313/pages/u11.html#challenge).

## Study a unit

Expand a section, select a unit and choose **Prelecture**, **Checkpoint** or **Homework**. Open **Notes** from the top of any activity. Use the links above the lesson to switch activities or the arrow beside them to jump to another unit. On small screens, **Menu** opens the current list of slides or problems.

| Activity | What you can do |
| --- | --- |
| Prelecture | Watch a silent animation and predict the next step. |
| Checkpoint | Explain your reasoning, submit an answer and compare the feedback with earlier attempts. |
| Homework | Try the engineering challenge on your own. For help, watch a **Worked Example** or follow **Guided Practice**. |
| Notes | Review formulas and examples, then change the inputs in an experiment to test your predictions. |

Open **Hint** to revisit an idea, then choose **Return to question**. In guided practice, a correct answer or opening the solution reveals the next part. The numbered links jump directly to individual parts.

All answer checks run in the browser. Answers and explanations are readable in the source, so use the questions for practice.

Numeric answers accept expressions such as `13/14`, `sqrt(2)`, `5!`, `choose(10,4)`, `exp(-3)`, `Phi(1.5)` and `Q(1.5)`. Use the units indicated and enter the number alone. Each question specifies an absolute tolerance in the source.

### Playback and printing

Follow the English captions or read the transcript with equations. Select a timestamp to revisit a passage or enable **Pause after each idea**. If your browser cannot play H.264 video, follow the transcript.

With focus on the video, use Space to play or pause, the left and right arrows to seek five seconds, C for captions and F for fullscreen where supported. Select an exercise diagram to enlarge it and press Escape to close it.

**Print Assignment View** collects an entire activity. **Worksheet** prints a challenge on its own. Check **Include answers** to add explanations. Saved responses, attempts and personal notes are excluded from these print views.

### Progress on this device

The site keeps answers, up to 20 attempts per question, draft reasoning, playback preferences and the last topic in browser storage. People using the same browser profile can see that work. The course has no analytics, external runtime services or gradebook connection.

If the browser blocks storage, you can still follow a timed hint within the unit and return to your draft. Copy your work before leaving or reloading the page. If you edit the same answer in two tabs, the browser keeps the most recently saved draft.

Browser storage for local files varies. For consistent progress across pages, run the local server from `examples/ece313/` with Python 3.11 or later.

```sh
python3 -B serve.py
```

Open the printed address. The server uses port 8777 when available. Use the same browser profile, host and port when returning. Stop the server with Ctrl+C.

## Adapt the course

Start with the [ECE 210 authoring guide](../README.md#make-one-edit-and-check-its-effect), then [build the lamp example](../README.md#ece-313--which-outcomes-share-a-reading). This [editable pilot](../pilots/ece313/) uses Course Workflow.

The complete course has its own page builder. Copy `examples/ece313/` outside the checkout, edit the source in that copy and regenerate the pages.

| To change | Edit |
| --- | --- |
| Unit titles, lesson order, notes and experiments | [notes.json](source/notes.json) |
| Board drawings, lesson text, pacing, captions and stills | [Animation guide](source/boards/README.md) |
| Predictions, checkpoints, guided practice, hints and feedback | [exercises.json](source/exercises.json) |
| Engineering challenges and solutions | [challenges.json](source/challenges.json) |
| Exercise diagrams | [Drawing guide](source/figures/README.md) |
| Interactive experiments | [experiments.js](assets/experiments.js) and [experiments.css](assets/experiments.css) |
| Page generation | [build.cjs](source/build.cjs) and [questions.cjs](source/questions.cjs) |
| Navigation, playback and exercises | [reader.js](assets/reader.js), [player.js](assets/player.js) and [practice.js](assets/practice.js) |

In the lesson data, each note lists its clips in order. Question reviews such as `01.spaces.4` point to the fourth passage of a clip. The builder calculates the timestamp from the generated timeline. Choice answers use zero-based indices. Written fields support inline math enclosed in dollar signs. Display formulas use TeX without delimiters.

With Node.js 22.12 or later and Python 3.11 or later, run these commands from the copied course folder containing `source/` and `serve.py`. The first command installs the pinned build dependencies. KaTeX generates MathML when building the pages.

```sh
npm --prefix source ci --ignore-scripts
python3 -B -m source.figures
npm --prefix source run build
npm --prefix source test
python3 -B source/check.py
```

The checker verifies offline links, review timestamps, question answers, diagrams, posters and embedded captions. Add `--media` to inspect silent video streams and durations with FFprobe. Rebuilding the media is optional and uses the tools listed in the animation guide.

For browser checks, install Playwright in a separate development environment. The walkthroughs use isolated browser contexts for local files and HTTP. Pass `--fallback` to test the transcript path in a browser build without H.264 support.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium firefox
python3 -B source/browser_test.py
python3 -B source/browser_test.py --browser firefox
```

## Reuse and credit

- Original software, generators and tests use the [MIT license](LICENSE). The reader and player adapt code from the independent Circuits and Signals course. Retain both copyright notices.
- Original lessons, questions, feedback, data, drawings, animations and captions use [Creative Commons Attribution 4.0 International](LICENSE-content.txt). Credit **Engineering Probability contributors**, link to the source you used and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), retain applicable notices and identify changes. The same division between software and teaching materials applies to the generated pages.
- The bundled Latin variable font is Nunito by the Nunito Project Authors. Its [SIL Open Font License 1.1](assets/nunito-OFL.txt) accompanies the font from [@fontsource-variable/nunito 5.3.1](https://www.npmjs.com/package/@fontsource-variable/nunito/v/5.3.1). Development dependencies retain their own licenses.

For corrections, include the unit, the activity and a calculation or example that illustrates the issue. Please contribute only material you have the right to share.
