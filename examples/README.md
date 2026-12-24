# From a working course to your first unit

The two engineering courses are **independently authored study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC)**. They have no official university affiliation or endorsement.

Start with **ECE 210**. Watch a meter change the circuit it measures, then build a short version that asks learners to choose a connection. Use **ECE 313** to try the same teaching technique with a probability model.

The links below open HTML lessons from an extracted repository or local clone. On a code hosting site, download the files first. Run the commands from the top of the checkout.

## ECE 210 · When does a buffer help?

Open [Circuits and Signals](ece210/index.html) and go to [Unit 3, Op-amp voltage follower](ece210/pages/u03.html#slide-5). Pause at 0:20, before the meter appears. The sensor has an open-circuit voltage of 2 V and a series resistance of 10 kΩ. What would a 10 kΩ meter read? Draw the return path for the current before playing the rest.

| Open terminals | Meter connected through a follower |
|---|---|
| ![A 2 V sensor with 10 kΩ in series and an open port](ece210/assets/boards/u03-summary-start.webp) | ![The amplifier supplies the 10 kΩ meter while its input draws no current from the sensor](ece210/assets/boards/u03-summary-end.webp) |

Two frames from [ECE 210](ece210/README.md) by Circuits and Signals contributors, [CC BY 4.0](ece210/LICENSE-content.txt).

The meter alone forms a voltage divider. With equal resistances it reads 1 V. The follower separates the two current paths, so the meter reads 2 V if the output can supply 0.2 mA. Compare the [meter checkpoint](ece210/pages/u03.html#check-1), [current limit animation](ece210/pages/u03.html#slide-current) and [unit notes](ece210/pages/u03.html#topic-4). Which assumption would you change to make a learner reconsider using the follower?

### Build the pilot

The [pilot catalog](pilots/ece210/course.json) connects two units. Start with the three activities under `loading`. Inspect the route, build a silent site with Python 3.10 or later and open `../sensor/index.html`.

```sh
python -B -m courseflow route examples/pilots/ece210 loading --details
python -B -m courseflow build examples/pilots/ece210 ../sensor --strict
python -B -m courseflow check ../sensor
python -B -m courseflow timeline ../sensor meter sensor
```

| Open this source | What to look for in the pilot |
|---|---|
| [Prelecture · meter.json](pilots/ece210/activities/meter.json) | The `connect` cue holds for a prediction. In `divide`, the words “One volt” reveal the reading. Find that event in the timeline. The feedback wire appears later, when it becomes part of the reasoning. |
| [Checkpoint · check.json](pilots/ece210/activities/check.json) | Try **2 V** on the first part. The response addresses the equal split. Open **Hint** and follow the link to `meter/sensor/divide`. The target uses a cue ID so that it survives a change of pace. |
| [Homework · limits.json](pilots/ece210/activities/limits.json) | The new sensor gives 3 V. The meter needs 0.375 mA for an accurate buffered reading, but only 0.2 mA is available. Learners must compare two errors before choosing a connection. |

### Make one edit and check its effect

From the checkout root, copy the pilot to a new folder. If you already created `../meter-lab` from the main README, use that copy. Give it a new `id` in `course.json` so learners get separate saved work.

```sh
python -B -m courseflow init ../meter-lab --template ece210
```

In the copy of `activities/limits.json`, raise both occurrences of the current limit in the problem statement to **0.25 mA**. Work it out before editing the answer. The 8 kΩ meter now reads 2 V through the follower. It also reads 2 V directly. Set the key for `buffered` to `2` and the one for `closer` to `"tie"`. Move the feedback for `tie` to the newly incorrect `direct` choice, revise both distractor explanations and update the solution. Mark your changes in `contentNotice` and retain the credits.

```sh
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html`. Submit the old answer, review the feedback, then try the tie. The compiler checks the record structure and links. This boundary case checks the physics.

### Extend the idea to a second unit

In the second unit the meter still needs current. What else draws current once the feedback wire becomes a voltage divider?

```sh
python -B -m courseflow route ../meter-lab gain --details
python -B -m courseflow timeline ../meter-site gain divider
```

1. In [course.json](pilots/ece210/course.json), find `gain` and its `requires` list. The prerequisite names the earlier unit, `loading`. Each unit has its own lesson and checkpoint.
2. Watch [gain.json](pilots/ece210/activities/gain.json) return a quarter of the output to the amplifier. Holding the input at 0.5 V now calls for 2 V at the output. The 4 kΩ meter takes 0.5 mA and the feedback divider takes 0.25 mA.
3. In [gain-check.json](pilots/ece210/activities/gain-check.json), try counting only the meter current. Follow the review link and trace both paths to ground.
4. Experiment with the resistor values in [the notes](pilots/ece210/activities/gain-notes.json). Then compare two dividers with the same gain in [design.json](pilots/ece210/activities/design.json). Try the design problem first, then use the optional guided steps to check your method.

To add a third unit, choose a new design decision, work out a boundary case and assign distinct activity IDs. Add the unit after `gain`, list `gain` in `requires` if you rely on the amplifier model, then inspect the new route before building. The [format guide](../docs/format.md) describes the activity records.

## ECE 313 · Which outcomes share a reading?

In [Probability with Engineering Applications](ece313/index.html), watch [What can the display hide?](ece313/pages/u01.html#slide-spaces). Count how many lamp patterns give each reading. Then try [the sensor checkpoint](ece313/pages/u01.html#check-1). A display with two colors can group very different numbers of outcomes.

```sh
python -B -m courseflow route examples/pilots/ece313 readings --details
python -B -m courseflow build examples/pilots/ece313 ../lamps --strict
python -B -m courseflow check ../lamps
```

Open `../lamps/index.html`. In [patterns.json](pilots/ece313/activities/patterns.json), two arrows converge on a single reading. In [alarm.json](pilots/ece313/activities/alarm.json), try **2/3** and trace the hint back to the two middle rows. In [packets.json](pilots/ece313/activities/packets.json), the three patterns that produce two set flags stay the same. Changing the probability of the all-clear packet changes their combined probability from 3/8 to 3/14.

For your own unit, write two cases that look alike and demand different decisions. Draw the feature that distinguishes them. Point feedback at that feature, then remove the drawing for the final problem. The [teaching playbook](../docs/teaching.md) and [unit brief](../convert-course/assets/unit-brief.md) can help you plan it.

## Explore the complete editions

The full sites run offline. Each uses a custom page generator and pre-rendered silent video. The two [pilots](pilots/) are separate adaptations for `courseflow`. Use the pilots for the CLI commands above. For saved progress over HTTP, run one full course's loopback server with Python 3.11 or later and open the address it prints.

| Edition | Local server | Follow a lesson through its sources |
|---|---|---|
| [ECE 210](ece210/README.md) | `python -B examples/ece210/serve.py` | Find `u03-summary` in [films](ece210/source/films.json), Unit 3 in [units](ece210/source/units.json) and the [rendering guide](ece210/source/boards/README.md). |
| [ECE 313](ece313/README.md) | `python -B examples/ece313/serve.py` | Match `u01-spaces` in [films](ece313/source/films.json) to the [notes](ece313/source/notes.json), [exercises](ece313/source/exercises.json) and [drawing routines](ece313/source/boards/art01.py). |

For a full rebuild, copy the chosen edition outside the checkout. Treat its folder as the repository root in its own README. Keep the [licenses and attribution](../docs/rights.md#engineering-courses) with your changes. Both editions offer independent practice with visible solution keys.
