# From a demonstration to an independent decision

A learner should be able to solve a different problem after the lesson. Decide what would count as evidence before drawing the first slide.

## Change the assumption that mattered

In the [ECE 210 pilot](../examples/README.md), a voltage follower keeps a meter from loading a sensor. A learner could finish the demonstration with the rule “always use a follower.” In the [first unit’s homework](../examples/pilots/ece210/activities/limits.json), the amplifier can supply only 0.2 mA. Which connection gets closer to the sensor’s open-circuit voltage? Ask for both readings and then a choice. This separates a calculation error from a mistaken design rule.

In the [second unit’s experiment](../examples/pilots/ece210/activities/gain-notes.json), double both feedback resistances. The gain stays the same. Which branch draws less current? The [design problem](../examples/pilots/ece210/activities/design.json) asks learners to choose between two networks that give the same nominal gain. Only one can drive the meter within the current limit. Ask learners to predict the other network’s actual output to check their reasoning.

Try the same move in [ECE 313](../examples/pilots/ece313/activities/packets.json). Keep the patterns that trigger a particular reading fixed and change how often the generator produces them. A learner who gets the first probability right by counting must decide whether counting alone still works.

## Plan the difficult case first

In the final Lantern Basin assignment the learner has two observations, a known starting amount, a reporting rule and no flow meter. The learner must find a **range**, explain its endpoints and promise a departure time. The first temptation is to divide the gap by the time of the first successful check. This gives one rate consistent with the observations. The trap is treating it as the only one.

1. **Solve the independent problem.** Derive both inequalities directly from the two readings. Cross-check by considering the earliest and latest possible crossing. Substitute each limiting rate into the actual log. Confirm dimensions and the direction of each comparison.
2. **Design the checkpoint.** Change just the equality rule. Ask whether each endpoint still qualifies. Guessing the same pattern as in the demonstration now fails. Make a plausible error useful by pointing back to a check the learner can perform.
3. **Choose a demonstration.** Try two rising lines on the same labeled axes. One reaches the mark exactly at the late inspection. The other crosses earlier. Ask what the log would say. Let the learner see why the same two entries can hide very different histories.
4. **Remove scaffolding.** Let the learner adjust the starting level and rate. Then ask for an interval with a new gap and a different deadline. Offer a separate worked example with smaller values. Its numbers should never answer the assigned problem.
5. **Change an assumption.** Turn the handle between checks. A single rate no longer describes the run. Ask which conclusions survive. An isolated correct calculation cannot establish this distinction.

The [lesson](../courseflow/examples/demo/activities/calibration.json), [checkpoint](../courseflow/examples/demo/activities/calibration-check.json) and [assignment](../courseflow/examples/demo/activities/dispatch.json) contain the actual sequence.

## Direct a board

| Moment | Spoken task | Visible state |
|---|---|---|
| Set up | Name the quantities, units and fixed conditions. | Show only the evidence available to the learner. Label both axes immediately. |
| Predict | Ask for a choice the learner can already make. | Hold the drawing still for at least five seconds. Withhold the answer from the caption, thumbnail and navigation title. |
| Change | Describe one operation and say the relevant word naturally. | Move or trace only what changes. Stop motion before starting a calculation. |
| Derive | Read the sign, grouping and units. Say why the operation is permitted. | Keep useful earlier ink. Mark the same term in the source and destination. Reserve space before adding new terms. |
| Check | Recover the original observation or test an extreme case. | Leave enough time to compare the completed working. Clear it when assumptions change. |
| Transfer | Change one meaningful condition. | Present a new problem without the answer or a prefilled first step. |

Use a straightforward speaking voice. Explain the next step in terms of what was just observed. If a listener has to see a minus sign to know it was there, revise the spoken line. If a transcript reader has to watch a pointer to identify an object, name it. A second line on the board should answer a question raised by the first. Keep still pictures still during reasoning.

Name each slide after the concept or condition a learner would search for. Put questions inside the slide. Retain stable IDs through renames. Use a change in the learner's decision to choose where to split. Keep the count of required clips and their duration separate from optional examples and problem-solving time.

## Choose an assessment

* Give each independently gradable decision its own control. One complex value is a single result. A plot with a justification calls for a drawing and a written explanation.
* Put units outside number inputs. Set absolute tolerance near zero and relative tolerance for scaled quantities. Try two equivalent representations and a value just beyond the boundary.
* Use a distractor a learner might actually choose. Give a way to check its premise. Leave the correct result for the worked solution. A useful hint points at an earlier idea and leaves the key decision open.
* Treat a free explanation as a judgment task. State observable criteria, such as axes with units, two slopes and a continuous joining point. A character count says little about reasoning.
* If the next problem merely changes the digits, add a second task that changes a condition or asks the learner to construct a counterexample.

## Review one route

Ask someone unfamiliar with the problem to predict before the reveal and solve the last case independently. Record what they attempted, where they asked for help and what changed on the next try. Keep the record private. Test a wrong field alongside a correct one and a blank. Follow the hint to the relevant sentence, return, retry, reopen the first attempt and reload. Review an earlier assignment link after editing the lesson.

Browser checks establish how the site behaves. A fresh learner's solution provides different evidence about what the lesson taught. Report them separately.
