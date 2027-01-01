<h1 align="center"><img src="docs/previews/gpt-dragon.svg" width="52" align="absmiddle" alt="GPT, the white dragon girl"> Course Workflow</h1>
<p align="center"><strong>GPT is the GOAT</strong></p>

Study electronics, signals, probability and linear algebra in your browser or build an offline course with Python.

| Course | Try a lesson | Offline folder under `examples/` |
|---|---|---|
| [ECE 110](https://nuvrix1.github.io/course-workflow/ece110/) | [Two models of one source](https://nuvrix1.github.io/course-workflow/ece110/pages/u07-lesson.html#slide-model) | [ece110/site](examples/ece110/README.md) |
| [ECE 210](https://nuvrix1.github.io/course-workflow/ece210/) | [Voltage follower](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5) | [ece210](examples/ece210/README.md) |
| [ECE 313](https://nuvrix1.github.io/course-workflow/ece313/) | [Normal curve](https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7) | [ece313](examples/ece313/README.md) |
| [MATH 416](https://nuvrix1.github.io/course-workflow/math416/) | [Orthogonal projection](https://nuvrix1.github.io/course-workflow/math416/pages/u08.html#slide-closest) | [math416/site](examples/math416/README.md) |

[Download all four courses and the toolkit](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip). Extract the ZIP and open `index.html` in the course folder above. Your browser saves your work locally.

These unofficial UIUC study guides cover 49 units with 470 silent animations and 927 practice questions. Captions, transcripts and answers are available offline. Try a circuit model in ECE 110 Notes or work through a proof in MATH 416.

## Build a sample course

From the extracted folder, run these commands with Python 3.10+ and SQLite.

```sh
python -B -m courseflow init ../meter-lab --template ece210
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html`. [Edit a lesson](examples/README.md) or [start your own course](docs/production.md).

[Conversion skill](convert-course/SKILL.md) · [Course format](docs/format.md) · [Contributing](CONTRIBUTING.md) · [Privacy and licenses](docs/rights.md)
