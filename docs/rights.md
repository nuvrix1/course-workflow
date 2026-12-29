# Privacy and redistribution

## What ships

The toolkit, documentation text and fictional examples under `courseflow/examples` use the [MIT license](../LICENSE). Keep the copyright and permission notice with copies and substantial portions. Sites built with Course Workflow include `LICENSE.txt` for the player and `CREDITS.txt` for the resources. Use the course-level `contentNotice` to identify your own work and preserve credit for material you adapt.

Treat every course notice and figure credit as public text. Site builds, site checks and reading exports reject common local paths, links with embedded credentials and hidden direction changes in credits. Review the final credits and the extracted ZIP yourself. An automated check cannot recognize every private reference.

## README mascot

ZipZipPipe illustrated the [white dragon girl](previews/gpt-dragon.webp) as a fan interpretation of ChatGPT. She appears in the fourth image of [*AI娘化* on Pixiv](https://www.pixiv.net/artworks/148186519). We removed the white background, resized the illustration and converted it to WebP.

The artist requires credit and permits only noncommercial use. This artwork is excluded from the toolkit’s MIT license and the courses’ CC BY 4.0 terms.

## Engineering courses

The two engineering courses are independently authored study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC). They have no official university affiliation or endorsement. The full editions include their editable sources, pages, captions, silent animations, still images and a licensed font. Their practice keys are visible. They contain no course archives, official assignments or assessment banks, recordings, voice models, learner records or proprietary platform files.

| Course | Teaching material and required credit | Software | Bundled font |
|---|---|---|---|
| [ECE 210](../examples/ece210/README.md) | Circuits and Signals contributors · [CC BY 4.0](../examples/ece210/LICENSE-content.txt) | [MIT](../examples/ece210/LICENSE) | [Nunito OFL 1.1](../examples/ece210/assets/nunito-OFL.txt) |
| [ECE 313](../examples/ece313/README.md) | Engineering Probability contributors · [CC BY 4.0](../examples/ece313/LICENSE-content.txt) | [MIT, both notices](../examples/ece313/LICENSE) | [Nunito OFL 1.1](../examples/ece313/assets/nunito-OFL.txt) |

Teaching materials include text, equations as presented, practice, feedback, illustrations, captions, animations and lesson data. The same division applies within the generated pages. When sharing an adaptation, name the contributors, link to the source edition and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), retain applicable notices and indicate what changed. Keep the software and font notices with those files. Separately installed development dependencies keep their own terms.

The [ECE 210](../examples/pilots/ece210/course.json) and [ECE 313](../examples/pilots/ece313/course.json) pilots adapt these teaching materials under CC BY 4.0. Each catalog documents the changes in `contentNotice`, which the build copies into `CREDITS.txt`. Illustrations reproduced in the [walkthrough](../examples/README.md) retain the course content license.

The [README lesson previews](previews/) retain the teaching materials’ CC BY 4.0 license. The voltage follower uses selected frames from the study site’s adaptation of ECE 210 Unit 3. The sensor pilot screenshots show the player and an example hint edit with a simulated answer. The ECE 313 preview shows the Unit 6 calculator as the cutoff changes. The captures are cropped and the animations are shortened. The [social preview](../pages/social-preview.png) redraws the same ECE 210 voltage follower for the repository and study site under CC BY 4.0.

The [course and pilot previews](../pages/previews/) redraw the ECE 210 low-pass filter and sensor circuit and the ECE 313 normal curve and lamp patterns. These illustrations retain the contributors’ CC BY 4.0 licenses and credits listed above.

The Python package contains the toolkit and its small fictional examples. The engineering courses are available in the repository and source ZIP. A spoken demo built with public synthetic resources is a separate output.

The shared player adapts controls and styles from both engineering editions. Retain all three copyright notices in the [toolkit license](../LICENSE) when distributing the player. Generated sites include that license in `LICENSE.txt`.

## Upstream review

| Dependency or asset | Use and obligations |
|---|---|
| [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M) and [ONNX conversion](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/tree/1939ad2a8e416c0acfeecc08a694d14ef25f2231) | The upstream cards mark the model Apache-2.0. The separately downloaded pinned graph, tokenizer and two public style tables stay outside the site and source. The renderer exposes an extra duration output in memory and blends two styles. The upstream training disclosure also credits [Koniwa](https://github.com/koniwa/koniwa) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). It also credits the SIWIS speech database under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No training audio is supplied. |
| [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) | If you redistribute model files or modified software under this license, provide the license, preserve applicable notices and attribution, include relevant NOTICE material where present and mark modifications. No trademark or speaker endorsement is implied. |
| [Pronunciation lexicon license](https://github.com/cmusphinx/cmudict/blob/74790861f652b15e4ac49015a90074ad62a27690/LICENSE) | The dictionary is a separate download. Its permissive terms require retention of the copyright, conditions and disclaimer on redistribution. The toolkit does not bundle the lexicon or its Python wrapper. |
| [Nunito](https://github.com/googlefonts/nunito) via [Fontsource](https://www.npmjs.com/package/@fontsource-variable/nunito/v/5.3.1) | The optional Latin variable WOFF2 is copied unchanged with the package's complete SIL Open Font License 1.1 notice. Keep both files. Do not sell the font itself. If modifying it, observe reserved names and the OFL terms. The surrounding course keeps its own license. |
| [NumPy](https://numpy.org/doc/stable/license.html), [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt), [ONNX](https://github.com/onnx/onnx/blob/main/LICENSE), [ONNX Runtime](https://github.com/microsoft/onnxruntime/blob/main/LICENSE) and [pyloudnorm](https://pypi.org/project/pyloudnorm/) | Separately installed speech dependencies. The first two use BSD-style licenses with additional notices in some wheels. ONNX is Apache-2.0. The runtime and loudness meter use MIT. Retain each package's notices if distributing its code or binaries. |
| [Pillow](https://pillow.readthedocs.io/en/stable/about.html#license), [pypdf](https://pypdf.readthedocs.io/), [lxml](https://lxml.de/copyright.html) | Optional image reader, document reader and static tracer. Pillow uses the permissive HPND-style imaging license, often identified as MIT-CMU. The latter two use BSD-style terms. Native libraries in wheels may carry separate notices. |
| [Playwright](https://github.com/microsoft/playwright-python/blob/main/LICENSE) and [Node.js](https://github.com/nodejs/node/blob/main/LICENSE) | External test tools. Playwright is Apache-2.0. Node's license includes MIT and dependency notices. The browsers have their own licenses. No browser or engine is included. |

See [the exact file pins](../courseflow/assets.py). Setup uses HTTPS and SHA-256 checks. A future version of an upstream project can have different terms. Re-review any dependency before mirroring it, shipping a container or providing a new service. This review covers the described packaging and cannot determine rights to your particular source material, output or use in every jurisdiction.

## Protect the people and the content

1. Keep inputs, indexes, local examples under development, generated speech, reports and builds outside the checkout. Keep previous versions under your control. Do not point a general web server at the authoring directory.
2. Treat source extraction as a private aid. Hidden text, document properties and even visible worked solutions may identify people. The public builder reads an explicit course catalog. It never copies a source directory wholesale. Confirm ownership or permission for every copied, adapted or quoted item.
3. Check names, affiliations, dates, personal notes, answer logs, URLs, local paths, generated transcripts, filenames, internal IDs, images, source maps, comments and archive metadata. The site builder strips raster metadata and clears hidden colors in fully transparent pixels. Partially transparent pixels retain their colors. Remove sensitive content from the source image and inspect the published copy. Do not include a personal recording or speaker profile. A technology license is separate from consent and rights in a voice.
4. The player stores drafts, earlier versions, graded attempts, drawings and preferences in the browser's local storage. It does not send them back to the server. Anyone with access to that browser profile may see them. Use a private device or an appropriate isolated learner profile. Storage can be blocked or evicted. File URL storage varies by browser. For reliable cross-page work, use one consistent local HTTP address.
5. The `courseflow serve` command binds to loopback and exposes only generated files named in the inventory. Use the included `serve.py` inside each full engineering edition for its static site. Site files include answer keys and are for study. Do not put confidential answer keys, live exams, analytics endpoints or credentials in them.
6. Use the [verification checklist](verification.md) before distributing a project. The reviewed source allowlist protects filenames. It cannot protect sensitive edits to allowed files. Hashes detect changes between reviews. A separate human review remains necessary.
7. A publishing account, commits, signatures, build logs and uploads can disclose identity. Decide on a publishing identity and permission to distribute before creating remote history or sharing artifacts.
