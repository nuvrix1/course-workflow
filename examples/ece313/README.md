# ECE 313 · Probability with Engineering Applications

[Open the course](https://nuvrix1.github.io/course-workflow/ece313/)

Independent study guide for UIUC ECE 313. No university affiliation or endorsement.

## Try a lesson

- **Unit 1.** How many [lamp patterns](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#slide-spaces) give the same meter reading? [Predict the color on another meter](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#check-1).
- **Unit 6.** Set the [Gaussian sensor](https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7) cutoff 1.5 standard deviations above the mean. Compare the shaded area with the upper tail. Enter a probability to find its cutoff.
- **Unit 9.** [Slice a joint density](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#slide-split). Which side has more probability? [Move the slice](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#slide-q-split), then [share a transmit window](https://nuvrix1.github.io/course-workflow/ece313/pages/u09.html#challenge).
- **Unit 11.** Vary the correlation in a [measurement model](https://nuvrix1.github.io/course-workflow/ece313/pages/u11.html#topic-5). How do the conditional mean and variance change? [Correct a timing error](https://nuvrix1.github.io/course-workflow/ece313/pages/u11.html#challenge).

Watch a silent **Prelecture** or read its transcript. Test your prediction in **Checkpoint**, then try **Homework**. Use **Notes** for experiments and **Hint** to revisit a step. **Worksheet** prints the challenge without your responses.

Answers are visible in the source. Use these questions for practice. Enter numbers in the displayed unit. Expressions like `13/14`, `choose(10,4)`, `Phi(1.5)` and `Q(1.5)` work too.

## Study offline

[Download the ZIP](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip), extract it and open `examples/ece313/index.html` with JavaScript enabled.

The browser saves drafts, preferences and up to 20 attempts per question. Anyone sharing your profile can see them. If storage is blocked, copy your work before leaving.

For consistent storage across pages, run `python3 -B serve.py` in `examples/ece313/` with Python 3.11+. Reuse the printed address (usually `http://127.0.0.1:8777/`) and browser profile.

## Edit a lesson

Copy `examples/ece313/` outside the checkout and work in that copy.

- Edit each unit’s `goal`, Notes introduction (`opening`), lesson order and notes in [notes.json](source/notes.json), practice in [exercises.json](source/exercises.json) and homework challenges in [challenges.json](source/challenges.json).
- Give each clip in [films.json](source/films.json) and each practice slide a distinct topic `title`. Keep questions in the lesson and preserve slide IDs when renaming a topic.
- Number choices from zero. Reviews like `01.spaces.4` link to the fourth passage of the clip. Set an absolute tolerance for each numeric answer.
- Wrap inline math in dollar signs. Use bare TeX for display formulas.
- Follow the [animation guide](source/boards/README.md) or [diagram guide](source/figures/README.md) for artwork.

Rebuild and check with Node.js 22.12+ and Python 3.11+.

```sh
npm --prefix source ci --ignore-scripts
python3 -B -m source.figures
npm --prefix source run build
npm --prefix source test
python3 -B source/check.py
```

Add `--media` to the last command to check videos with FFprobe.

<details>
<summary>Browser tests</summary>

Use a separate Python environment.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium firefox
python3 -B source/browser_test.py
python3 -B source/browser_test.py --browser firefox
```

Add `--fallback` for browsers without H.264 playback.

</details>

## Reuse

[Teaching materials](LICENSE-content.txt) use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit **Engineering Probability contributors**, link to the source and license, retain notices and identify changes.

[Software](LICENSE) uses MIT. Keep both copyright notices. Nunito by the Nunito Project Authors uses [SIL OFL 1.1](assets/nunito-OFL.txt).
