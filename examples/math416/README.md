# MATH 416 · Abstract Linear Algebra

Open [the course outline](site/index.html) in a browser with JavaScript enabled. The ten units progress from systems and vector spaces through linear maps, projections, singular values and Jordan form. The 103 silent animations include captions and transcripts. Each unit has an interactive model in Notes, a worked example in Guided practice and a set of proof problems.

Try [row operations with exact fractions](site/pages/u01-notes.html#row-operations) on three systems in Unit 1. In Unit 3, [test two lines for closure](site/pages/u03.html#slide-film-closure) and [work through the exchange argument](site/pages/u03-proofs.html#slide-proof-exchange) for the size of a basis. Revisit row reduction in Unit 5 to [test two matrices for invertibility](site/pages/u05-notes.html#row-operations).

## Try a projection

1. [Project a vector onto a line](site/pages/u08.html#slide-closest). Find the factor that makes the residual perpendicular to the line. Use the [interactive diagram](site/pages/u08-notes.html#explore) to explain why moving in either direction makes the distance larger.
2. [Test a slanted projection](site/pages/u08-check.html). Does applying a map twice and getting the same output establish orthogonality?
3. [Project onto a plane](site/pages/u08-homework.html). Calculate the squared distance and prove that the map equals its adjoint. Compare your argument with the criteria and worked proof. For extra practice, [find an adjoint in orthonormal coordinates](site/pages/u08-proofs.html#slide-proof-adjoint).

The 233 questions include 247 automatically checked responses and 20 written arguments for self-comparison. A correct calculation leaves the proof for you to assess. **Your submissions** lets you review an earlier argument while editing the current one. Your browser saves drafts and attempts locally.

## Edit or rebuild

From the [repository root](../../README.md), run the following with Python 3.10+ and SQLite. Use new destinations for the copy, site and ZIP.

```sh
python -B -m courseflow init ../algebra --template math416
python -B -m courseflow build ../algebra ../algebra-site --strict
python -B -m courseflow check ../algebra-site
python -B -m courseflow pack ../algebra-site ../algebra.zip
```

Edit your copy of [the lesson](source/activities/u08.json), [checkpoint](source/activities/u08-check.json) or [proof](source/activities/u08-homework.json) and rerun the build and check. To serve the bundled course locally, run `python -B -m courseflow serve examples/math416/site` from the repository root.

## Reuse

Independent practice for UIUC MATH 416. No university affiliation or endorsement. The contributors’ scripts and diagrams were adapted for silent playback with editable drawings and equations. The edition also includes their reference notes, proof explanations, practice feedback and interactive models. These examples include visible answers and exclude official assignments and exams.

Credit **Abstract Linear Algebra contributors** for the [teaching materials](LICENSE-content.txt), link to the source and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), keep notices and describe changes. The [player and Notes code](site/LICENSE.txt) use MIT and [Nunito](site/assets/OFL.txt) uses SIL OFL 1.1. See [credits](site/CREDITS.txt).
