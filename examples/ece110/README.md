# ECE 110 · Introduction to Electronics

Open [the course outline](site/index.html) in a browser with JavaScript enabled. The 14 units cover charge and power, circuit models, semiconductor devices, digital logic and solar cells. They include 107 silent animations with captions and 182 questions with 208 automatically checked responses. Each unit has a lab graph, an interactive model in Notes and a worked example in Guided practice.

## Try a source model

1. [Connect a load](site/pages/u07-lesson.html#slide-film-sag) to a battery. Why does the terminal voltage drop? Review the [two limiting cases](site/pages/u07-notes.html#slide-extra-note-2).
2. In [the two equivalent circuits](site/pages/u07-lesson.html#slide-model), predict the short-circuit current of a 9 V source with 3 kΩ of series resistance. Compare the terminal voltages in [the graph](site/pages/u07-lesson.html#slide-lab).
3. [Double the resistance](site/pages/u07-check.html) while keeping the open voltage fixed. Explain how the Norton current must change.
4. [Test a replacement supply](site/pages/u07-practice.html) using two measurements. Enter one result and submit it before trying the other two. For help, open **Hint** or [work through a different pair of readings](site/pages/u07-guide.html#slide-film-worked).

In Unit 12, [compare the two transistor approximations](site/pages/u12-lesson.html#slide-model-choice) before using the load line to predict a voltage.

The browser keeps drafts and attempts in your profile. Numeric entries accept expressions such as `9/3`. Use the units shown beside each field. Written notes are optional. Print views leave out your work and hide answers until requested.

## Edit or rebuild

From the [repository root](../../README.md), run the following with Python 3.10+ and SQLite. Use new destinations for the copy, site and ZIP.

```sh
python -B -m courseflow init ../electronics --template ece110
python -B -m courseflow build ../electronics ../electronics-site --strict
python -B -m courseflow check ../electronics-site
python -B -m courseflow pack ../electronics-site ../electronics.zip
```

Edit your copy of [the lesson](source/activities/u07-lesson.json), [checkpoint](source/activities/u07-check.json) or [practice](source/activities/u07-practice.json) and rerun the build and check. To serve the bundled course locally, run `python -B -m courseflow serve examples/ece110/site` from the repository root.

## Reuse

Independent practice for UIUC ECE 110. No university affiliation or endorsement. The contributors’ lesson scripts and diagrams were adapted for silent playback with editable drawings and equations. The edition also includes their reference notes, practice feedback and interactive models. Answers are visible in the source. Hardware labs and official assignments are outside this guide.

Credit **Introduction to Electronics contributors** for the [teaching materials](LICENSE-content.txt), link to the source and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), keep notices and describe changes. The [player and Notes code](site/LICENSE.txt) use MIT and [Nunito](site/assets/OFL.txt) uses SIL OFL 1.1. See [credits](site/CREDITS.txt).
