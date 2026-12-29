# ECE 210 · Circuits and Signals

[Open the course](https://nuvrix1.github.io/course-workflow/ece210/) · [Try the sensor example](https://nuvrix1.github.io/course-workflow/pilots/ece210/)

Independent study guide for UIUC ECE 210. No university affiliation or endorsement.

## Try a lesson

- **Unit 3.** Why does a 2 V sensor read 1 V when you connect a meter? Watch [the voltage follower](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5), [predict the buffered reading](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#check-1), then [design a feedback divider](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#challenge).
- **Unit 11.** Move the end of the [convolution window](https://nuvrix1.github.io/course-workflow/ece210/pages/u11.html#topic-1) from 2 s to 4 s. When do the signed areas cancel? [Try a ramp](https://nuvrix1.github.io/course-workflow/ece210/pages/u11.html#guided).
- **Unit 14.** Change the [feedback gain](https://nuvrix1.github.io/course-workflow/ece210/pages/u14.html#topic-3) across the stability boundary. Compare the pole position with the time response.

Watch a silent **Prelecture** or read its transcript. Test your prediction in **Checkpoint**, then try **Homework**. Use **Notes** for diagrams and **Hint** to revisit a step. **Worksheet** prints the challenge without your responses.

Answers are visible in the source. Use these questions for practice. Enter numbers in the displayed unit. Expressions like `3/4` and `sqrt(2)` work too.

## Study offline

[Download the ZIP](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip), extract it and open `examples/ece210/index.html` with JavaScript enabled.

The browser saves drafts, preferences and up to 20 attempts per question. Anyone sharing your profile can see them. If storage is blocked, copy your work before leaving.

For consistent storage across pages, run `python3 -B serve.py` in `examples/ece210/` with Python 3.11+. Reuse the printed address (usually `http://127.0.0.1:8776/`) and browser profile.

## Edit a lesson

For a small first edit, follow the [examples guide](../README.md) with the [sensor pilot](../pilots/ece210/). The full course has its own builder. Copy `examples/ece210/` outside the checkout and work in that copy.

- Edit lessons and questions in [units.json](source/units.json) and formulas in [equations.json](source/equations.json).
- Number choices from zero. Numeric `tolerance` defaults to the larger of 0.001 and 0.5% of the target magnitude.
- Use `retry` for a prompt, `mistakes` for specific wrong answers, `feedback` for the solution and `review` for a slide and cue.
- Follow the [animation guide](source/boards/README.md) for drawings and captions.

Rebuild and check with Node.js 22.12+ and Python 3.11+.

```sh
npm --prefix source ci --ignore-scripts
python3 -B source/checkpoint_art.py
python3 -B source/practice_art.py
python3 -B source/question_art.py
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

[Teaching materials](LICENSE-content.txt) use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit **Circuits and Signals contributors**, link to the source and license, retain notices and identify changes.

[Software](LICENSE) uses MIT. Nunito by the Nunito Project Authors uses [SIL OFL 1.1](assets/nunito-OFL.txt).
