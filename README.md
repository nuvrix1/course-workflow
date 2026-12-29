<h1 align="center"><img src="docs/previews/gpt-dragon.svg" width="64" align="absmiddle" alt="GPT, the white dragon girl"> Course&nbsp;Workflow</h1>
<p align="center"><strong>GPT is the GOAT</strong></p>

Study circuits and probability in your browser or build an offline course with Python.

| Course | Try a lesson | Offline |
| --- | --- | --- |
| [ECE&nbsp;210](https://nuvrix1.github.io/course-workflow/ece210/) | [Why does a 2&nbsp;V sensor read 1&nbsp;V?](https://nuvrix1.github.io/course-workflow/#follower) | [ZIP](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece210-course.zip) |
| [ECE&nbsp;313](https://nuvrix1.github.io/course-workflow/ece313/) | [Split a normal curve into equal areas](https://nuvrix1.github.io/course-workflow/ece313/pages/u06.html#topic-7) | [ZIP](https://github.com/nuvrix1/course-workflow/releases/download/v1.2.0/ece313-course.zip) |

To study offline, unzip the course and open `index.html`. Your browser saves your work locally.

These unofficial UIUC study guides include answer keys.

## Build a sample course

[Download and extract the source](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip). From the extracted folder, run these commands with Python 3.10+ and SQLite.

```sh
python -B -m courseflow init ../meter-lab --template ece210
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html`. [Edit a lesson](examples/README.md) or [start your own course](docs/production.md).

[Course format](docs/format.md) · [Contributing](CONTRIBUTING.md) · [Privacy and licenses](docs/rights.md)
