# Edit a lesson

A pilot is a short, editable course. Try the [ECE 210 sensor](https://nuvrix1.github.io/course-workflow/pilots/ece210/) or [ECE 313 lamps](https://nuvrix1.github.io/course-workflow/pilots/ece313/). The full [ECE 210](ece210/README.md) and [ECE 313](ece313/README.md) courses have separate build instructions.

## Build the pilot

Use Python 3.10+ with SQLite from the [repository root](../README.md). If you already built the sensor pilot, skip to the edit.

```sh
python -B -m courseflow init ../meter-lab --template ece210
python -B -m courseflow build ../meter-lab ../meter-site --strict
python -B -m courseflow check ../meter-site
```

Open `../meter-site/index.html`. In **Unit 1 → Checkpoint**, submit **2 V** for the 4 V sensor. Open **Hint** and follow **Voltage across the meter** to review the equal split. Choose **Return to question** and compare the 3 kΩ and 1 kΩ resistors.

## Change the hint

In `../meter-lab/activities/check.json`, replace the first [`hint`](pilots/ece210/activities/check.json) with “Both resistors carry the same current. Which has the larger voltage drop?” Keep the JSON quotes.

Rerun `build` and `check`, reload the checkpoint and open **Hint**. Check your wording, then submit **1 V**.

## Change the answer

Open your copy of [`activities/limits.json`](pilots/ece210/activities/limits.json). In the question, change both occurrences of 0.2 mA to 0.25 mA.

1. The 8 kΩ meter now reads 0.25 mA × 8 kΩ = 2 V. The direct reading is also 2 V. Set the `buffered` key to `2` and the `closer` key to `"tie"`.
2. Under `errors`, replace `tie` with `direct`. Update both explanations and the solution.
3. Rebuild and check. In **Unit 1 → Homework**, try the old answer of 2 V, 1.6 V and **Direct connection**. Then try 2 V for both and **Equal errors**.

## Try probability

```sh
python -B -m courseflow init ../lamp-lab --template ece313
python -B -m courseflow build ../lamp-lab ../lamp-site --strict
python -B -m courseflow check ../lamp-site
```

Open `../lamp-site/index.html`. In **Checkpoint**, try **2/3**. Follow [**Hint**](pilots/ece313/activities/alarm.json) to the [four lamp patterns](pilots/ece313/activities/patterns.json). Three trigger the alarm. Why is the answer **3/4**?

For your own course, choose a new `id` in `course.json` to separate saved work. Update the title and notices, [keep the credits](../docs/rights.md#engineering-courses) and [plan your first unit](../docs/teaching.md).
