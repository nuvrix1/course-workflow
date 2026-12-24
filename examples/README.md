# From a working course to your first unit

The engineering courses are **independently authored study resources for ECE 210 and ECE 313 at the University of Illinois Urbana-Champaign (UIUC)**. They have no official university affiliation or endorsement.

Start with **ECE 210**. Watch a meter change the circuit it measures, then ask learners to choose a connection. The [sensor example](https://nuvrix1.github.io/course-workflow/pilots/ece210/) shows how to teach that decision. The [lamp example](https://nuvrix1.github.io/course-workflow/pilots/ece313/) applies the same approach to probability. These short, editable courses are called **pilots**.

Lesson links open the study site. To follow along offline or edit a pilot, use a current checkout or [download and extract the source ZIP](https://github.com/nuvrix1/course-workflow/archive/refs/heads/main.zip). Run the commands from the folder containing `courseflow/` and `examples/`. The editable projects are in `examples/pilots/`. The v1.1.0 release ZIPs use the earlier player.

## ECE 210 · When does a buffer help?

Watch [Unit 3, Op-amp voltage follower](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-5) in the complete course. Offline, open `examples/ece210/index.html` and choose **Unit 3 → Prelecture → Op-amp voltage follower**. Pause at 0:20, before the meter appears. The sensor has an open-circuit voltage of 2 V and a series resistance of 10 kΩ. What would a 10 kΩ meter read? Draw the return path for the current before playing the rest.

| Open terminals | Meter connected through a follower |
|---|---|
| ![A 2 V sensor with 10 kΩ in series and an open port](ece210/assets/boards/u03-summary-start.webp) | ![The amplifier supplies the 10 kΩ meter while its input draws no current from the sensor](ece210/assets/boards/u03-summary-end.webp) |

Frames from [ECE 210](ece210/README.md) by Circuits and Signals contributors, [CC BY 4.0](ece210/LICENSE-content.txt).

The meter and sensor resistance form a voltage divider. With equal resistances the meter reads 1 V. The follower separates the two current paths, so the meter reads 2 V if the output can supply 0.2 mA. Compare the [meter checkpoint](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#check-1), [current limit animation](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#slide-current) and [unit notes](https://nuvrix1.github.io/course-workflow/ece210/pages/u03.html#topic-4). Which assumption would you change to make a learner reconsider using the follower?

### Build the pilot

In the [sensor example catalog](pilots/ece210/course.json), find the unit with ID `loading`. Its Prelecture, Checkpoint and Homework IDs match the filenames in the table below. Use Python 3.10 or later to inspect the route, build the silent site and check its timing.

```sh
python -B -m courseflow route examples/pilots/ece210 loading --details
python -B -m courseflow build examples/pilots/ece210 ../sensor --strict
python -B -m courseflow check ../sensor
python -B -m courseflow timeline ../sensor meter sensor
```

Open `../sensor/index.html` in a browser. The pilots use `"layout": "engineering"` in `course.json` to follow the complete courses’ navigation. Choose **Prelecture**, **Checkpoint** or **Homework** in the outline. Use the lesson bar to switch activities or open **Notes** in units that include them.

Compare each activity in Unit 1 with its source.

| Open this source | What to look for in the pilot |
|---|---|
| [Prelecture · meter.json](pilots/ece210/activities/meter.json) | The `connect` cue holds for a prediction. In `divide`, the words “One volt” reveal the reading. Find that event in the timeline. The feedback wire appears later, when it becomes part of the reasoning. |
| [Checkpoint · check.json](pilots/ece210/activities/check.json) | Try **2 V** on the first part. The response addresses the equal split. Open **Hint** and follow the link to `meter/sensor/divide`. The target uses a cue ID so that it survives a change of pace. |
| [Homework · limits.json](pilots/ece210/activities/limits.json) | The new sensor gives 3 V. The meter needs 0.375 mA for an accurate buffered reading, but only 0.2 mA is available. Learners must compare two errors before choosing a connection. |

### Make one edit and check its effect

From the checkout root, copy the sensor example to a new project. If you already created `../meter-lab` from the main README, use that copy.

```sh
python -B -m courseflow init ../meter-lab --template ece210
```

1. In `../meter-lab/course.json`, give the course a new `id` so learners get separate saved work. Choose a short `title` and adapt `studyNotice` and `disclaimer` to your course. Describe your changes in `contentNotice` and retain the credits.
2. In `../meter-lab/activities/limits.json`, raise both occurrences of the current limit in the problem statement to **0.25 mA**. Calculate the readings before editing the answer.
3. Check your result. The 8 kΩ meter now reads 2 V through the follower and 2 V directly. Set the key for `buffered` to `2` and the one for `closer` to `"tie"`.
4. Move the feedback for `tie` to the newly incorrect `direct` choice, revise both distractor explanations and update the worked solution.

```sh
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html` and select **Unit 1 → Homework**. Submit the old answer of 2 V directly, 1.6 V through the follower and **Direct connection**. Review the feedback, then try 2 V for each reading and **Equal errors**. The compiler checks the record structure and links. This boundary case checks the physics.

### Extend the idea to a second unit

Open **Unit 2 → Prelecture**. The meter still needs current. What else draws current once the feedback wire becomes a voltage divider?

```sh
python -B -m courseflow route ../meter-lab gain --details
python -B -m courseflow timeline ../meter-site gain divider
```

1. In [course.json](pilots/ece210/course.json), find `gain` and its `requires` list. The prerequisite names the earlier unit, `loading`. Each unit has its own lesson and checkpoint.
2. Watch the divider return a quarter of the output to the amplifier. Holding the input at 0.5 V now calls for 2 V at the output. The 4 kΩ meter draws 0.5 mA and the divider draws 0.25 mA. Compare the animation with the cues in [gain.json](pilots/ece210/activities/gain.json).
3. In **Checkpoint**, try counting only the meter current. Follow the review link in **Hint** and trace both paths to ground. Compare the feedback with [gain-check.json](pilots/ece210/activities/gain-check.json).
4. Choose **Notes** in the lesson bar and scroll to **Sensor range at fixed gain**. Double the ground resistance and find the corresponding formula in [gain-notes.json](pilots/ece210/activities/gain-notes.json).
5. In **Homework**, compare two dividers with the same gain. Try the design problem before using the optional guided steps. Review how [design.json](pilots/ece210/activities/design.json) links them.

To extend the pilot, choose a new design decision, work out a boundary case and assign distinct activity IDs. Add the unit after `gain`, list `gain` in `requires` if you rely on the amplifier model, then inspect the new route before building. The [format guide](../docs/format.md#engineering-layout) shows how to use the same layout in a new project.

## ECE 313 · Which outcomes share a reading?

Watch [What can the display hide?](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#slide-spaces) in the complete course. Offline, open `examples/ece313/index.html` and choose **Unit 1 → Prelecture**. Count how many lamp patterns give each reading. Then try [the sensor checkpoint](https://nuvrix1.github.io/course-workflow/ece313/pages/u01.html#check-1). A display with two colors can group very different numbers of outcomes.

Build the lamp example from its [pilot catalog](pilots/ece313/course.json).

```sh
python -B -m courseflow route examples/pilots/ece313 readings --details
python -B -m courseflow build examples/pilots/ece313 ../lamps --strict
python -B -m courseflow check ../lamps
```

Open `../lamps/index.html`. In [patterns.json](pilots/ece313/activities/patterns.json), two arrows converge on a single reading. In [alarm.json](pilots/ece313/activities/alarm.json), try **2/3** and trace the hint back to the two middle rows. In [packets.json](pilots/ece313/activities/packets.json), the three patterns that produce two set flags stay the same. Changing the probability of the all-clear packet changes their combined probability from 3/8 to 3/14.

For your own unit, write two cases that look alike and demand different decisions. Draw the feature that distinguishes them. Point feedback at that feature, then remove the drawing for the final problem. The [teaching playbook](../docs/teaching.md) and [unit brief](../convert-course/assets/unit-brief.md) can help you plan it.

## Explore the complete editions

Each complete course uses its own page generator and pre-rendered silent video. The `courseflow` commands above build the [pilots](pilots/). For consistent progress across pages in a complete course, run its local server with Python 3.11 or later and open the address it prints.

| Edition | Local server | Follow a lesson through its sources |
|---|---|---|
| [ECE 210](ece210/README.md) | `python -B examples/ece210/serve.py` | Find `u03-summary` in [films](ece210/source/films.json), Unit 3 in [units](ece210/source/units.json) and the [rendering guide](ece210/source/boards/README.md). |
| [ECE 313](ece313/README.md) | `python -B examples/ece313/serve.py` | Match `u01-spaces` in [films](ece313/source/films.json) to the [notes](ece313/source/notes.json), [exercises](ece313/source/exercises.json) and [drawing routines](ece313/source/boards/art01.py). |

For a full rebuild, copy the chosen course folder outside the checkout and run the commands in its README from that copy. Keep the [licenses and attribution](../docs/rights.md#engineering-courses) with your changes. Both editions offer independent practice with visible solution keys.
