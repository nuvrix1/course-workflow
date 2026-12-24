# Course format, version 1

An edition contains `course.json` and one `activities/ID.json` per referenced activity. Use UTF-8, distinct JSON keys and ordinary files. Text is escaped. No template evaluates arbitrary HTML, Python or JavaScript. Unknown fields and inconsistent references fail validation. Inspect the [starter](../courseflow/examples/starter) and [Lantern Basin](../courseflow/examples/demo) for complete records.

## Identity and sequence

```json
{
  "schema": 1,
  "id": "mosaic",
  "edition": "first",
  "title": "Mosaic workshop",
  "sections": [{
    "id": "orders",
    "title": "Planning a border",
    "units": [{
      "id": "corners",
      "title": "Counting corners once",
      "goal": "Decide whether a turn counts a tile twice.",
      "prelecture": "border",
      "checkpoint": "strips",
      "homework": "order"
    }]
  }]
}
```

Start IDs with a lowercase letter. Subsequent groups of letters and digits may be joined by single hyphens. Keep IDs at most 64 characters and avoid device names such as `con`. Use `edition` to separate incompatible offerings. Set `contentNotice` to the rights notice for the teaching material. It appears in the site's credits. The optional `language` sets the document language. The built-in voice reads American English.

Add a `notes` activity ID, an array of `practice` activity IDs and an array of earlier unit IDs in `requires` as needed. The prelecture and checkpoint belong to one unit each. Reuse a homework ID to share one assignment. Each contributor links to it. The required route visits it once, after the final contributing checkpoint. Notes and extra practice are supplementary. Order comes from arrays. Piece names, menu numbers and saved-work keys are distinct.

An activity has a `title`, a nonempty `slides` array and an optional estimate `solve` in minutes. Insert `{"storyboard":"tables/lesson.csv"}` or `{"bank":"tables/practice.csv"}` in the array to generate one or more slides from a [spreadsheet](spreadsheets.md) during each build. At least one slide must be required. Every slide has `id`, a descriptive `title` and `kind`. Add `optional: true` to keep an example outside the required Next path, or `aliases` with old slide IDs for incoming links. Avoid titles that reveal the answer. The authoring outline, player and right-hand menu use the same title.

| Kind | Content |
|---|---|
| `reading` | `body` contains paragraphs. An optional static `scene` or `figure` illustrates the point. |
| `board` | A compact sequence of lines and spoken `cues` with diagram description `alt`. |
| `film` | A `scene` with timed `cues`, useful for calculations or changing diagrams. |
| `problem` | Required `parts` and optional shared `body`, `figure` or static `scene`. Set `guided` on an optional slide to unfold the next step after success or a requested solution. |
| `lab` | `body` and a bounded `lab` specification for an interactive graph. |

## Engineering layout

To use the [ECE 210 layout](../examples/pilots/ece210/course.json), add `"layout": "engineering"` beside `"title"` at the top level of `course.json` and rebuild from a current checkout. Omit `layout` or set it to `"default"` for the standard player. The v1.1.0 compiler predates this option.

Choose a short `title`. Use `studyNotice` for a line below the outline toolbar and `disclaimer` for the footer. Adapt these optional fields to your audience or omit them. Keep credits, rights and a description of your changes in `contentNotice`.

The outline links to **Prelecture**, **Checkpoint** and **Homework**. The required sequence stays the same. If a unit defines `notes`, learners can open **Notes** from the lesson bar and scroll between topics. Try **Unit 2 → Prelecture → Notes** in the [sensor example](../examples/README.md#build-the-pilot).

For a worksheet, open the arrow beside the activity links and choose **Print Assignment View**. Practice questions have blank answer spaces by default. **Include answers** adds the worked solutions from the project. **Return to activity** reopens the same slide or problem.

The engineering pilots use the checkout’s bundled Nunito font. With an installed CLI, pass `--font examples/ece210/assets` or `--font examples/ece313/assets` from the checkout root to include Nunito and its license. Without the bundled font, the browser uses a system font.

## A first board

The [short template](../templates/board.json) can be inserted as a single object in `slides`. Each cue has a stable `id`, a spoken `say`, and optionally a `label` for transcript links. Use `write` for plain text or `formula` for a typeset line. Give `at` a unique phrase in that cue. The line will appear when the phrase begins. An idea without new ink can explain an existing line. By default a new line clears earlier ones. Set `keep` to one or two to retain that many immediately preceding lines. If rows must move up, choose a later trigger to give the motion time to settle.

Use `predict: true` after an actual question. A prediction holds for 5.2 seconds by default. The validator enforces five quiet seconds even when motion must settle first. Other cues default to 2.5 seconds, and the completed board gets at least 2.3 seconds after an action. `hold` is measured in seconds. On a result, use `answer: true` and anchor the ink to the first revealing word. That word also begins a new caption. Avoid a tiny fragment of caption before a protected word. Rewrite the sentence if necessary.

## Specify a diagram

```json
{
  "id": "interval",
  "kind": "film",
  "title": "Time between signals",
  "scene": {
    "alt": "A time axis with an opening mark at two minutes and a closing mark at five.",
    "start": ["axis","left","right","label"],
    "items": {
      "axis": {"type":"arrow","at":[120,315],"to":[830,315]},
      "left": {"type":"text","at":[255,363],"text":"2"},
      "right": {"type":"text","at":[695,363],"text":"5"},
      "label": {"type":"text","at":[480,445],"text":"Time (min)"},
      "run": {"type":"line","at":[255,315],"to":[695,315],"width":8,"color":"blue"},
      "delta": {"type":"math","at":[480,95],"text":"5-2=3"}
    }
  },
  "cues": [
    {
      "id":"extent","label":"The duration",
      "say":"The gate opens at minute two. It closes at minute five. How long was the gate open?",
      "events":[{"at":"minute two","trace":["run"],"ms":1450}],
      "predict":true
    },
    {
      "id":"answer","label":"Elapsed time",
      "say":"Start at two and count up to five. Three minutes pass while the gate is open.",
      "events":[{"at":"three","show":["delta"],"answer":true}]
    }
  ]
}
```

Coordinates use a 960 × 720 board with the origin at top left. Keep labels, equations and drawings in the upper 575 units. The area below stays clear for captions and controls. `scene.alt` describes the problem without disclosing its answer. A live scene initially shows only the IDs in `start` and any graph axes. A static scene shows all items and omits `start`. The printed lesson resolves the final state of each passage. Thumbnails use the initial state.

Order `scene.items` from back to front. Preserve that order when formatting JSON. Alphabetizing the drawing keys can put a filled shape on top of a label, hiding it. The [ECE 210 source symbol](../examples/pilots/ece210/activities/meter.json) draws its circle before its polarity marks.

| Item type | Parameters |
|---|---|
| `text`, `math` | Center at `at: [x,y]`. Set `text` and optional numerical `size`. Anchor `start`, `middle` or `end`. Plain text supports `bold`. |
| `line`, `arrow` | `at` and `to` are endpoints. |
| `box`, `image` | `at` is top left. `size` is `[width,height]`. An image names a `figure`. |
| `circle` | `at` is the center. `r` gives radius. |
| `path`, `area` | `points` is a list of at least two coordinate pairs. An area closes the polygon. |
| `curve`, `dot` | Plot `points` or `at` as data coordinates on declared axes. |

Set `color`, `fill`, stroke `width` and `dash` where applicable. Colors can be six-digit hexadecimal strings or `ink`, `red`, `blue`, `green`, `gold`, `gray`, `white`, `sky` or `none`. Give an axis a quantity and units at first appearance. A scene with a plot includes `"axes":{"x":["Time (min)",0,8,1],"y":["Water (L)",0,20,4]}`. Entries are label, minimum, maximum and tick spacing. Up to twenty divisions are supported on each axis. An optional `area` is `[x,y,width,height]`. Use a static tick grid across related changes.

A film cue has `id`, `label` and `say`. Use short passages with ordinary spaces and punctuation attached to words. Each `events` entry specifies `at` and one or more operations.

| Operation | Value and effect |
|---|---|
| `show`, `hide` | List of item IDs to fade in or out. |
| `trace` | List of lines, paths or curves to draw from their first point. |
| `mark` | List of items to underline temporarily. |
| `focus` | List of related terms to emphasize together. |
| `move` | Map from item ID to `[dx,dy]` measured from its original position. Later moves use the same origin. |
| `frame` | Map from box ID to absolute `[x,y,width,height]`. Interpolation is linear, useful for constant-rate filling. |

Use `ms` for the duration of all actions at the same event. Use separate events for different durations. The normal fade lasts 400 ms. Motion and underlines need time to finish. Each `at` accepts a unique word or phrase, an occurrence such as `["first",2]` for the second occurrence, or a zero-based word index. Trigger words are matched without surrounding punctuation or case. Use an event-level `answer` to protect a result. Do not simultaneously animate an unrelated diagram and rearrange the algebra.

For spoken speed and term overrides see [narration](narration.md). For a compact calculation see [the joining lesson](../courseflow/examples/demo/activities/valves.json). The [final lesson](../courseflow/examples/demo/activities/calibration.json) compares inequalities, constructs intervals and tests a changing assumption.

## Type mathematics

Plain paragraphs, prompts, labels, solutions and static choices can contain inline math between `\(` and `\)`. Escape backslashes in JSON, as in `"Compare \\(r=\\frac{a}{b}\\) with zero."`. A `math` drawing uses just the formula. The small parser generates native MathML. It supports grouping braces, fractions, square roots, subscripts, superscripts, ordinary symbols, `\text{words}`, and common commands such as `\times`, `\div`, `\le`, `\ge`, `\pi`, `\theta`, `\sum` and `\int`. The complete [symbol list](../courseflow/mathtext.py) is short. Plain Unicode is also useful. Use plain text in menu titles, select options, spoken cues and numeric answers. Check browser font support for every symbol.

## Questions and answers

Each part is an independent submission group with an `id`, `prompt`, `fields` array and `solution`. Each field needs an `id`, `label` and `type`. Part IDs are unique within an activity. Field IDs are unique within a part.

```json
{
  "id":"gap",
  "prompt":"A crate holds twelve units. Five have arrived. How many remain?",
  "fields":[
    {"id":"missing","label":"Amount still needed","type":"number","key":7,"unit":"units","abs":0,"rel":0,
     "feedback":"Add your result to what has already arrived."}
  ],
  "hint":"Draw the empty places.",
  "note":"Reasoning (optional)",
  "solution":"Five filled places and seven empty ones account for twelve."
}
```

| Type | Key and checking |
|---|---|
| `number` | A JSON number. Accept a finite arithmetic expression within the larger of `abs` and `rel` times the magnitude of the key. Both default to 0.000001. Set both to zero for exact integers. |
| `complex` | `[real,imaginary]`. Enter one result such as `(1-j)/2`. Distance uses the complex modulus. |
| `choice`, `select` | `choices` maps stable IDs to labels. `key` is one ID. Optional `errors` maps distractor IDs to specific feedback. |
| `multi` | The key is an array of all required choice IDs. Use separate fields if the decisions should be graded individually. |
| `short` | Array of accepted strings. Case and runs of whitespace are normalized. |
| `written`, `sketch` | Provide `rubric` instead of a key. The learner compares with the criteria. A sketch includes undo and a text alternative. |

A number input supports decimals, scientific notation, parentheses, powers, common arithmetic operators, `pi`, `e`, `sqrt`, `abs`, `exp`, `log` and elementary trigonometric functions in radians. It has no access to program code. Put units in `unit`. This is a numeric checker. For a derivation or an identity over a domain, provide a rubric.

Use `hint` for a prompt that leaves work to do. A part's `review` array contains `{"target":"activity/slide/cue","label":"Review the graph"}` records. Targets also accept `activity/slide` and `activity/slide/part`. Cue IDs resolve against the current timing. `note` gives the label for optional ungraded reasoning. A wrong or partial submission never opens the solution automatically. Success opens it if every field is automatically graded and correct. A rubric remains a self-check.

Editing the title leaves saved work in place. A changed prompt, shared stem, field definition or explicit part `revision` separates incompatible drafts. The compiler also checks image pixels, alternative text and the drawing order of a shared diagram. When rebuilding an older problem with multiple drawing items, earlier drafts appear under **Earlier version**. Set `revision` for changes to assumptions outside the problem. Use `aliases` for old part links and keep stable IDs for saved work. Never reassign an ID to an unrelated task.

## Labs and images

A `lab` object contains `x` and `y` axes, `controls`, `curves` and optional `readings`. Define each slider with `id`, `label`, `min`, `max`, `step`, `value` and optional `unit`. Use short lowercase variable names, with `x` reserved for the horizontal coordinate. A curve is `{"label":"Water","expr":"start+rate*x"}`. A reading is `{"label":"Time","expr":"(14-start)/rate","unit":"min"}`. Only arithmetic and the supported real functions are accepted. Plots use 201 evenly spaced samples and a table of eleven values. Choose a range and sample density appropriate for smooth functions. Verify discontinuities separately.

To supply a raster illustration, add a `figures` object at course level. An entry maps an ID to `{"file":"art/diagram.png","alt":"Two unequal rows of tiles","rights":"owned","credit":"Original illustration"}`. Use `owned`, `licensed` or `public-domain` and give the exact credit required. A slide or part can name this ID in `figure`. A solution uses `solutionFigure`. Still PNG and JPEG files inside the project are decoded with Pillow, reoriented, stripped of metadata and encoded as PNG. The site includes only referenced figures. Inspect the pixels yourself for private details and verify the license allows conversion.
