# Course format, version 1

A project has one `course.json` and an `activities/ID.json` file for each activity. Use UTF-8 and unique JSON keys. Run `python -B -m courseflow lint ../project` to check fields and links.

## Identity and sequence

The [starter](../courseflow/examples/starter) has one unit.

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

- Keep IDs stable. Start with a lowercase letter and use lowercase letters, digits and single hyphens between groups. Limit IDs to 64 characters and avoid device names like `con`.
- Change `edition` for incompatible offerings. Use `contentNotice` for public credits, rights and changes. Set `language` to a language tag such as `en`.
- Arrays set the order. A unit can list earlier unit IDs in `requires`, one activity ID in `notes` and extra activity IDs in `practice`.
- Give each unit its own prelecture and checkpoint. Units can share notes, practice and homework. The required path visits shared homework once, after the last contributing checkpoint.

## Activities and slides

An activity needs a `title` and `slides` array. Optional `solve` estimates minutes. Use topic titles without question marks. Each slide has an `id`, a distinct `title` within the activity and a `kind`.

| Kind | Fields |
|---|---|
| `reading` | `body` array of paragraphs, optional static `scene` or `figure` |
| `board` | Diagram description `alt` and spoken `cues` with automatically placed lines |
| `film` | Custom `scene` and timed `cues` |
| `problem` | `parts`, optional shared `body`, `figure` or static `scene` |
| `lab` | `body` and interactive graph in `lab` |

Set `"optional": true` to skip a slide on the required path. Only optional problems can use `"guided": true` to reveal steps. Keep at least one required slide per activity. Checkpoints and homework need a required problem. In prelectures, make a board or film and a problem required to avoid a warning.

You can mix [CSV tables](spreadsheets.md) and JSON slides in one activity.

## Engineering layout

Add `"layout": "engineering"` to `course.json` for the [ECE 210 layout](../examples/pilots/ece210/course.json). Omit it for the default layout. Use `studyNotice` below the outline and `disclaimer` in the footer. Both are optional.

The engineering layout uses Nunito. With an installed CLI, run the build from the repository root with `--font examples/ece210/assets` or `--font examples/ece313/assets` to include the font and its license.

The outline and activity menu link to Notes and each optional `practice` activity by title. Use separate activities for guided examples and proofs so learners can return to either without changing the required sequence.

For interactive Notes, start from the [ECE 110 or MATH 416 template](../examples/README.md). Set `noteModels` in `course.json` to `"electronics"` or `"linear-algebra"`. In a Notes activity, set the integer `model` to the example number, 1–14 for electronics or 1–10 for algebra. For instance, [algebra model 1](../examples/math416/source/activities/u01-notes.json) includes a graph and three row-reduction exercises.

`courseflow init` copies the matching `models.js` and `models.css` and includes the credits and license. The build verifies both files against [reviewed hashes](../courseflow/assets.py) and rejects other scripts or styles supplied through these fields. If the files change unexpectedly, restore them from a fresh copy of the same template and rebuild.

## A first board

Copy the [board template](../templates/board.json) into `slides`. Give each cue an `id`, spoken `say` and optional transcript `label`. Use at most 85 words in `say`, with single spaces.

- Use `write` for text or `formula` for math. Omit both to discuss existing work.
- Set `at` to the phrase that reveals the line. The default is the first word. A new line clears the board unless `keep` retains one or two previous lines. Choose a later trigger if rows must move.
- Set `"predict": true` on a cue that ends in a question. The default `hold` is 5.2 seconds for predictions and 2.5 otherwise. Predictions require at least five quiet seconds after speech and motion.
- On a later cue, set `"answer": true` and trigger the line at the first revealing word. That word starts a new caption. See [narration](narration.md) for timing and pronunciation.

## Specify a diagram

Use a film to control positions and reveals. Each cue needs `id`, `label` and `say`.

```json
{
  "id": "interval",
  "kind": "film",
  "title": "Time between signals",
  "scene": {
    "alt": "A gate opens at minute two and closes at minute five.",
    "start": ["span"],
    "items": {
      "span": {"type":"text","at":[480,160],"text":"Open at 2 min, closed at 5 min"},
      "delta": {"type":"math","at":[480,320],"text":"5-2=3"}
    }
  },
  "cues": [
    {
      "id":"extent","label":"The gate",
      "say":"The gate opens at minute two and closes at minute five. How long was it open?",
      "predict":true
    },
    {
      "id":"answer","label":"Elapsed time",
      "say":"Subtract two from five. Three minutes passed.",
      "events":[{"at":"three","show":["delta"],"answer":true}]
    }
  ]
}
```

The 960 × 720 board starts at the top left. Keep drawings above y = 575 for captions. Describe the scene in `alt` without giving away the answer. List `items` from back to front so labels stay visible. A film opens with `start` and any axes. Static scenes omit `start` and show all items.

| Item | Coordinates and content |
|---|---|
| `text`, `math` | `at` is `[x,y]`. Supply `text`, optional `size` and `anchor` (`start`, `middle`, `end`). Plain text supports `bold`. |
| `line`, `arrow` | Endpoints `at` and `to` |
| `box`, `image` | Top left `at`, `size` of `[width,height]` and a `figure` ID for images |
| `circle` | Center `at` and radius `r` |
| `path`, `area` | At least two coordinate pairs in `points`. An area closes the polygon. |
| `curve`, `dot` | `points` or `at` in data coordinates on declared axes |

Style items with `width`, `dash`, `color` and `fill`. Colors accept `#RRGGBB`, `ink`, `red`, `blue`, `green`, `gold`, `gray`, `white`, `sky` or `none`.

For plots, add `"axes":{"x":["Time (min)",0,8,1],"y":["Water (L)",0,20,4]}`. Each axis uses `[label,min,max,step]` with up to 20 divisions. Optional `area` uses `[x,y,width,height]` within 930 × 500.

Each event needs `at` and at least one action. Match a unique phrase, a numbered occurrence like `["first",2]` or a zero-based word index. Matching ignores case and surrounding punctuation. Optional `ms` sets the duration for all actions in that event. Put `answer` on the revealing event.

| Action | Value |
|---|---|
| `show`, `hide` | IDs to fade in or out |
| `trace` | Line, path or curve IDs to draw from the start |
| `mark`, `focus` | IDs to underline or emphasize temporarily |
| `move` | Map each ID to `[dx,dy]` from its original position |
| `frame` | Map each box ID to absolute `[x,y,width,height]` |

## Type mathematics

Use inline math in paragraphs, prompts, labels, solutions and static choices. Escape backslashes in JSON, as in `"Compare \\(r=\\frac{a}{b}\\) with zero."`. A `math` drawing takes the formula alone. See [supported symbols](../courseflow/mathtext.py). Use plain text in titles, select options, speech and numeric answers.

The compiler produces native MathML for fractions, units, proof symbols and matrices. Use `pmatrix` for a matrix in parentheses or `array` with a column pattern like `{cc|c}` for an augmented matrix. In a timed scene, `"x\\phantom{=2y}"` reserves the space for the hidden terms. Reveal `"x=2y"` at the same position on the next step to keep the left side still. Use a blank line between paragraphs of a worked solution.

## Questions and answers

Each part is one submission. Keep part IDs unique within an activity and field IDs unique within a part.

```json
{
  "id": "gap",
  "prompt": "A crate holds twelve units. Five have arrived. How many remain?",
  "fields": [
    {"id":"missing","label":"Amount needed","type":"number","key":7,"unit":"units","abs":0,"rel":0}
  ],
  "hint": "Draw the empty places.",
  "solution": "Twelve minus five leaves seven empty places."
}
```

| Type | Answer |
|---|---|
| `number` | A numeric `key`. Put units in `unit`. |
| `complex` | `[real,imaginary]`. Learners enter one expression such as `(1-j)/2`. |
| `choice`, `select` | Map at least two IDs to labels in `choices`. The key is one ID. |
| `multi` | List all correct choice IDs in the key. |
| `short` | List accepted strings. Checking ignores case and repeated whitespace. |
| `written`, `sketch` | Omit `key` and give a `rubric` for self-assessment. |

Numeric and complex answers allow an error of `max(abs, rel × |key|)`. Both tolerances default to 0.000001. Set both to zero for exact answers. Numeric input supports arithmetic, powers, scientific notation, `pi`, `e`, `sqrt`, `abs`, `exp`, `log` and trigonometry in radians.

Use field `feedback` for errors or map distractor IDs to messages in `errors`. A part can include a `hint`, a `note` label for ungraded reasoning and a `review` array of links like `{"target":"activity/slide/cue","label":"Review the graph"}`. Targets also accept `activity/slide` or `activity/slide/part`.

Keep IDs stable for saved work. Use `aliases` for old slide or part links. Changes to prompts, shared stems, fields or diagrams can separate drafts. Set a new part `revision` when outside assumptions change.

## Labs and images

A `lab` needs `x` and `y` axes, `controls` and `curves`. Each control has `id`, `label`, `min`, `max`, `step`, `value` and optional `unit`. Use short lowercase variable names.

A curve like `{"label":"Water","expr":"start+rate*x"}` can use `x`. Optional `readings` like `{"label":"Time","expr":"(14-start)/rate","unit":"min"}` use controls alone. Expressions support arithmetic, `pi`, `sin`, `cos`, `sqrt`, `abs`, `exp` and `log`. Check discontinuities separately.

In the course `figures` map, assign each ID a record like `{"file":"art/diagram.png","alt":"Two rows of tiles","rights":"owned","credit":"Original illustration"}`. Use `owned`, `licensed` or `public-domain`. Reference the ID in `figure` or a part’s `solutionFigure`. Check visible details for privacy and confirm rights to convert still PNG or JPEG files to PNG.
