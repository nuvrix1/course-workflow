# Course workflow

Build an offline web course from your teaching materials. Start with the problem a learner should solve independently. Work back to a decision they might get wrong and demonstrate how to make it. Write the reasoning once. The compiler produces the outline, narrated boards, captions, transcript links, exercises, submission panels and printable sheets.

The fictional **Lantern Basin** course follows a ferry crew using a water clock. Predict a signal, adjust two valves, interpret a graph and decide whether a departure can be guaranteed. The final unit works through a measurement with incomplete evidence. It includes a counterexample, a second derivation and an interactive test stand.

## Try it

Use Python 3.10 or newer with its standard SQLite module from this directory. Keep output and work folders beside the checkout. No API account, Node build, browser extension or hosting service is needed.

```sh
python -B -m courseflow demo ../basin
python -B -m courseflow check ../basin
python -B -m courseflow serve ../basin
```

Open [the local course](http://127.0.0.1:8000/) or open the generated `index.html` directly. Use a consistent address for saved work. Stop the server with Ctrl+C. The command above makes a silent rehearsal with a playable clock, animated boards, timed captions and every exercise. For the **spoken edition**, use one of these routes.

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

Edit [the starter](courseflow/examples/starter/course.json) in your new project. Replace its three activity files with your own pilot. Give the project a distinct course ID before using it with learners. For the full example, pass `--template demo` to init. For an [editable spreadsheet course](docs/spreadsheets.md), use `--template workbook`. A [short board](templates/board.json) needs only spoken ideas, visible lines and their trigger words. A [spreadsheet](templates/exercises.csv) groups fields into multi-part tasks.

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

The compact outline leads to Notes, Prelecture, Checkpoint and Homework. Optional practice stays off the required route. A right-hand menu links to each slide or numbered part. Learners can seek by idea, change speed, pause after a thought or return from a hint to the same draft. Submission tabs preserve earlier attempts. Arithmetic, choices, multi-select and short answers are checked locally. Written work and sketches get comparison criteria.

The site is designed for study and practice. All keys and solutions travel with the static files. Use a separate trusted assessment system for consequential scores. There is no server-side gradebook or account sync. Review rights, answer keys, spoken notation and accessibility before distribution.

The [MIT license](LICENSE) covers the toolkit, fictional examples and documentation. The engineering courses use MIT for software, CC BY 4.0 for original teaching materials and SIL OFL 1.1 for the bundled Nunito font. See [credits and reuse](docs/rights.md#engineering-courses) before adapting them.

See [Contributing](CONTRIBUTING.md) for review, testing and packaging conventions.
