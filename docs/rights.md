# Privacy and licenses

## Before sharing

- Keep sources, indexes, reports, models and builds outside the checkout. Share only the [verified output](verification.md). Serve it with `courseflow serve` or the full course’s `serve.py`.
- Check permissions for text, images and voices. Remove personal information, private recordings, credentials and confidential exams. Inspect credits, captions, images, file metadata, archives and commit history. Automated checks catch only some leaks.
- Answer keys are visible. The player keeps drafts, attempts, drawings and preferences in the browser. Anyone using that profile may see them. Storage can be cleared or blocked. Use a private profile and the same local HTTP address for consistent progress across pages.

## Toolkit

The [MIT license](../LICENSE) covers the toolkit, documentation text and fictional examples. Keep all three copyright notices and the permission notice. Generated sites include `LICENSE.txt` and `CREDITS.txt`. Set `contentNotice` in `course.json` to credit your sources and describe changes.

## README mascot

The [dragon icon](previews/gpt-dragon.svg) redraws ZipZipPipe’s white dragon girl from the fourth image in [*AI娘化*](https://www.pixiv.net/artworks/148186519). The artist permits noncommercial use with credit. The mascot is excluded from the MIT and CC BY licenses.

## Engineering courses

These independent UIUC study guides have no university affiliation or endorsement. The four editions include original examples, illustrations, practice solutions and silent animations. Exclude official assessments and keys, instructor documents, recordings, voice profiles, platform assets, submissions and account data from public updates. A local study copy can contain material without redistribution rights.

| Source | Credit for teaching materials | Software | Nunito |
|---|---|---|---|
| [ECE 110](../examples/ece110/README.md) | [Introduction to Electronics contributors](../examples/ece110/LICENSE-content.txt) | [MIT](../examples/ece110/site/LICENSE.txt) | [OFL 1.1](../examples/ece110/site/assets/OFL.txt) |
| [ECE 210](../examples/ece210/README.md) | [Circuits and Signals contributors](../examples/ece210/LICENSE-content.txt) | [MIT](../examples/ece210/LICENSE) | [OFL 1.1](../examples/ece210/assets/nunito-OFL.txt) |
| [ECE 313](../examples/ece313/README.md) | [Engineering Probability contributors](../examples/ece313/LICENSE-content.txt) | [MIT, both notices](../examples/ece313/LICENSE) | [OFL 1.1](../examples/ece313/assets/nunito-OFL.txt) |
| [MATH 416](../examples/math416/README.md) | [Abstract Linear Algebra contributors](../examples/math416/LICENSE-content.txt) | [MIT](../examples/math416/site/LICENSE.txt) | [OFL 1.1](../examples/math416/site/assets/OFL.txt) |

Lessons, exercises, illustrations, captions, video and lesson data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the contributors, link to the source and license, keep notices and state what changed. Retain software and font notices separately.

These terms cover the contributions the authors have the right to license. Before opening or indexing a source, check the permitted use. Review redistribution rights separately for each explanation, diagram, question, answer and recording. Keep a private record of the source, permission and changes. Leave unresolved items out of shared files, including hidden data and comments.

ECE 210 and ECE 313 retain the authors’ unit introductions in Notes. ECE 110 and MATH 416 adapt independent scripts and drawings to silent animations, with original reference notes, practice feedback and worked examples. In those two editions, keep the additional contributor notice in `LICENSE.txt` with the interactive Notes code. The models’ example text and illustrations follow the teaching materials license.

The [ECE 210](../examples/pilots/ece210/course.json) and [ECE 313](../examples/pilots/ece313/course.json) templates describe their adaptations in `contentNotice`. The [social preview](../pages/social-preview.png) redraws the ECE 210 voltage follower. The [site previews](../pages/previews/) show a voltage divider, a filter, a normal curve and a vector projection under the same course credits and CC BY 4.0 terms.

## Optional resources

Check the [pinned versions](../courseflow/assets.py) before redistributing dependencies. Keep their licenses and notices, including those of bundled libraries.

- **Speech.** [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) and the [ONNX conversion](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231) use [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Retain any NOTICE material and mark modifications. The renderer reads durations and blends two styles locally. The model stays outside the course. Upstream credits [Koniwa](https://github.com/koniwa/koniwa) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and SIWIS under CC BY 4.0.
- **Pronunciation.** Keep the [dictionary copyright, conditions and disclaimer](https://github.com/cmusphinx/cmudict/blob/74790861f652b15e4ac49015a90074ad62a27690/LICENSE).
- **Font.** Keep [Nunito](https://github.com/googlefonts/nunito) and its [Fontsource](https://www.npmjs.com/package/@fontsource-variable/nunito/v/5.3.1) OFL 1.1 notice together. Respect reserved names and do not sell the font on its own.
- **Libraries and tests.** [NumPy](https://numpy.org/doc/stable/license.html), [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt), [pypdf](https://pypdf.readthedocs.io/) and [lxml](https://lxml.de/copyright.html) use BSD-style terms. [Pillow](https://pillow.readthedocs.io/en/stable/about.html#license) has its own imaging license. [ONNX](https://github.com/onnx/onnx/blob/main/LICENSE) and [Playwright](https://github.com/microsoft/playwright-python/blob/main/LICENSE) use Apache 2.0. [ONNX Runtime](https://github.com/microsoft/onnxruntime/blob/main/LICENSE), [pyloudnorm](https://pypi.org/project/pyloudnorm/) and [Node.js](https://github.com/nodejs/node/blob/main/LICENSE) use MIT. Browsers have separate terms.
