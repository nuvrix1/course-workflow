# ECE 313 · Probability with Engineering Applications

This is an independently authored study resource for ECE 313 at the University of Illinois Urbana-Champaign (UIUC). It has no official university affiliation or endorsement.

**[Open the course](index.html)** after downloading and extracting the ZIP. The pages run offline in a modern browser with JavaScript enabled.

Predict what a sensor will report, test your reasoning against a diagram, and use the same probability model to make an engineering decision. The 11 units cover counting, conditioning, inference, continuous distributions, joint laws, estimation and large samples.

## Try a lesson

- **Unit 1** · [What can the display hide?](pages/u01.html#slide-spaces) Count the lamp patterns behind each meter reading, then [predict the color on a different meter](pages/u01.html#check-1).
- **Unit 6** · [Explore a Gaussian sensor](pages/u06.html#topic-7). Move the cutoff to 1.5 standard deviations above the mean. Compare the shaded area with the upper-tail probability. For the inverse lookup, enter a probability in **Cumulative** or **Upper tail** and read the cutoff. The slider moves in hundredths. The numeric fields retain finer precision.
- **Unit 9** · [Slice a joint density](pages/u09.html#slide-split). Decide which side carries more probability when the height changes at a diagonal. [Move the slice](pages/u09.html#slide-q-split), then [share a transmit window](pages/u09.html#challenge).
- **Unit 11** · [Predict a measurement](pages/u11.html#topic-5). Change the correlation and see how the conditional mean and variance respond. [Try correcting a shared timing error](pages/u11.html#challenge).

## Study a unit

Open a section in the outline and choose an activity. Use the links above the lesson to switch activities or the arrow beside them to jump to another unit. On small screens, **Menu** opens the current list of slides or problems.

| Activity | Contents |
| --- | --- |
| Prelecture | 105 silent board animations and 51 prediction questions |
| Checkpoint | 41 scenarios with 71 questions, including optional reasoning prompts |
| Homework | 22 worked animations, 28 guided scenarios with 152 questions and 11 original engineering challenges with 42 questions |
| Notes | 87 topics with formulas, examples and links to the corresponding films |

The course includes 164 exercise diagrams and 41 interactive experiments across notes and guided hints. The Homework section is for independent practice. The 316 questions are checked locally and their explanations are available in the source.

Select **Hint** to revisit an idea or jump to a related passage. After a submission, review feedback or select a previous attempt. In guided practice, a correct answer or opening the solution reveals the next part. The numbered links jump directly to individual parts.

Numeric answers accept expressions such as `13/14`, `sqrt(2)`, `5!`, `choose(10,4)`, `exp(-3)`, `Phi(1.5)` and `Q(1.5)`. Use the units indicated and enter the number alone. Each question specifies an absolute tolerance in the source.

### Playback and printing

The 127 animations run for about 5 hours 17 minutes. English captions and the equations in the transcript follow a reading schedule generated from the lesson text. Select a timestamp to revisit a passage or enable **Pause after each idea**. The transcript also works in browsers without an H.264 decoder.

With focus on the video, use Space to play or pause, the left and right arrows to seek five seconds, C for captions and F for fullscreen where supported. Select an exercise diagram to enlarge it and press Escape to close it.

**Print Assignment View** collects an entire activity. **Worksheet** prints a challenge on its own. Check **Include answers** to add explanations. Saved responses, attempts and personal notes are excluded from these print views.

### Progress on this device

The site keeps answers, up to 20 attempts per question, draft reasoning, playback preferences and the last topic in browser storage. People using the same browser profile can see that work. The course has no analytics, external runtime services or gradebook connection.

If the browser blocks storage, you can still follow a timed hint within the unit and return to your draft. Copy your work before leaving or reloading the page. If you edit the same answer in two tabs, the browser keeps the most recently saved draft.

Browser storage for local files varies. For consistent progress across pages, use Python 3.11 or later to start the loopback server.

```sh
python3 -B serve.py
```

Open the printed address. The server uses port 8777 when available. Use the same browser profile, host and port when returning. Stop the server with Ctrl+C.

## Adapt the course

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

Use Node.js 22.12 or later and Python 3.11 or later from the project root. The first command installs the pinned build dependencies. KaTeX generates MathML when building the pages.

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
