# Teach a decision

Pick a rule a learner might take too far. Change one condition and ask for a prediction before showing the result.

## Does a voltage follower always help?

In [ECE 210](../examples/pilots/ece210/activities/limits.json), a 3 V sensor has 4 kΩ of series resistance. A meter adds an 8 kΩ load. A follower isolates the sensor but can supply only 0.2 mA. Which connection gives a reading closer to 3 V?

Ask for both readings before the choice. This helps distinguish an arithmetic error from a mistaken rule.

- **Direct** — The meter reads 3 × 8 / (4 + 8) = 2 V.
- **Follower** — Holding 3 V across 8 kΩ takes 0.375 mA. At the limit, the meter reads 0.2 mA × 8 kΩ = 1.6 V.

The direct connection is closer. If a learner predicts 3 V through the follower, ask how much current the meter would draw. Let them reconsider the choice.

## Try the same approach elsewhere

- [ECE 313](../examples/pilots/ece313/activities/packets.json) asks how often exactly two of three flags are set. Three of eight equally likely patterns qualify. Give `000` half the probability and split the rest evenly. The same patterns qualify, but their combined probability falls from 3/8 to 3/14.
- In [Lantern Basin](../courseflow/examples/demo/activities/dispatch.json), a tank needs 9 L. It is below the mark at minute four and at or above it at minute seven. Draw two constant rates that fit the log. Ask why 9/7 L/min works and 9/4 L/min fails. Which rate determines a guaranteed departure?

## Check the lesson

1. Label axes and units. Say each sign and condition aloud. Pause before revealing the answer, including in captions.
2. Check each decision separately. Test equivalent answers and tolerance boundaries. Give drawings and explanations explicit criteria.
3. Ask someone to solve a fresh case unaided. Record where they needed help, then revise and retest.
