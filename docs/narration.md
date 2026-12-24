# Direct a narrated lesson

The spoken edition combines locally synthesized speech and a time-driven vector board. The browser plays an ordinary WAV file. The board, transcript and captions follow its playback clock. No voice model runs on a learner's device. A silent rehearsal uses the same board and controls with an estimated clock.

## Set up the voice

```sh
python -m pip install -r requirements-voice.txt
python -B -m courseflow assets ../assets
python -B -m courseflow build ../project ../site --voice ../assets --font ../assets
```

Only the assets command downloads the pinned resources. See [the license review](rights.md). Use `--only voice` or `--only font` to limit the download. A verified set can be moved between machines. Keep it separate from teaching inputs, source, caches and learner files. The ONNX renderer uses a CPU. A GPU, cloud account, recording, enrollment phrase, speaker profile and training step are unnecessary.

The English preset uses 35% of the public `am_eric` style and 65% of `am_fenrir`, blended at runtime. The intended delivery is a conversational adult lecturer with a moderately high register, clear stresses, audible grouping of quantities and deliberate quiet after a question. These settings recreate delivery characteristics without training on a particular speaker or trying to identify one. The preset is an original synthetic performance.

## Write for the ear

| Board | Spoken wording |
|---|---|
| `14 − 2(t − 4)` | Begin with fourteen liters. Subtract two times the entire interval, t minus four. |
| `5/3 ≤ r < 5/2` | The rate is at least five thirds and strictly less than five halves, in liters per minute. |
| A turn in a graph | The handle turns now. The water already in the tank is still there. Where must the second line begin? |

Use separate fields for the displayed equation and the sound of the idea. Write out numbers, signs, units and abbreviations in `say`. The voice expects English prose and spoken descriptions of formulas. Check heteronyms such as *lead*, variables such as *a*, unfamiliar names, decimal points and negative signs. Use a full sentence per idea or several short related sentences. The limit is 85 words per idea and 510 phoneme tokens per synthesized passage. Split longer text at a natural pause.

Each cue may set `speed` from 0.60 to 1.30. Smaller values generally slow delivery. Start near 0.8 and listen. The demo uses about 0.78. Runtime speed is a separate learner preference. The playbar advances by 0.25× through 2× and wraps to 0.5×.

The voice uses a separately installed public pronunciation dictionary. Unknown words stop the build with the term to review. Give a course-level `pronounce` map or override it in a cue. A plain value is a sequence of words, a value beginning with `/` supplies the model's exact phonetic spelling. Keys are lowercase, one whitespace-delimited token each. The printed text is unchanged.

```json
{
  "id": "variable",
  "label": "A changing quantity",
  "say": "Call the first time capital a. The deckhand checks the clock.",
  "pronounce": {"a": "/ˈA", "deckhand": "deck hand"},
  "speed": 0.78
}
```

An override applies to every occurrence of that term in its scope. Keep a variable apart from an article with the same spelling. See the phoneme map in [voice.py](../courseflow/voice.py). No model code is downloaded or executed from a course file.

## Timing and acceptance

A pinned ONNX graph exposes the duration of each input phoneme. The compiler reads an extra tensor in memory and checks that its 600-sample frames exactly span the generated 24 kHz waveform. Excess initial quiet is trimmed with a lead-in for the first consonant. The decoder's onset correction is one 25 ms frame. This is an estimate of audible onset. Verify critical words in the actual audio.

The renderer applies short edge fades, speech loudness normalization toward −20 LUFS, a smoothed lookahead limiter and fourfold oversampled peak checks. The final WAV is mono signed 16-bit PCM. Timings, holds and filenames are derived from the same build. Captions use at most two lines and prefer thought boundaries. A protected result begins a new caption on its trigger word.

```sh
python -B -m courseflow timeline ../site border turn --start 8 --end 30
python -B convert-course/scripts/cue_sheet.py ../site/media/border--turn.vtt
python -B -m courseflow check ../site
```

The timeline reports time in milliseconds. `lead_ms` measures how early the caption containing a trigger appears relative to that trigger. Use `answer` to prevent advance disclosure. If a preceding phrase becomes too short, rewrite the sentence or move the trigger to the beginning of the thought. Give related terms room to settle before the next line arrives.

End a `predict` cue with a short question. Its last caption stays on screen through the hold, including when **Pause after each idea** stops the lesson. Check that the question makes sense on its own and the board still hides the answer.

A strict build promotes review warnings to errors. Check for passages above 182 words per minute, captions shorter than 1.2 seconds or faster than 18 characters per second, and an unusually low level or high peak. Machine checks cannot confirm pronunciation. Listen without the diagram, read the transcript alone, then compare both with the diagram at normal speed. Try a paused seek, a playing seek, an idea stop, two-line captions and the fastest playback rate.

## Reuse approved readings

```sh
python -B -m courseflow pack-takes ../.site.work ../readings.zip --font ../assets
python -B -m courseflow build ../project ../copy --takes ../readings.zip --strict
```

Set `contentNotice` in `course.json` before building. Include the author, source, applicable license and a description of changes to adapted material. The builder uses this public text for the site's credits and saves it with the successful build. When you export a pack, its `CREDITS.txt` carries your notice alongside the synthesis credits. Review it before sharing. Keep unpublished details, credentials and local file paths out of the notice.

The pack contains only the selected readings, timing and level measurements, license and credit notices, and optionally the pinned typeface with its license. The audio itself expresses the teaching material. Treat a real project's readings as private until reviewed.

When importing a ZIP or extracted pack with custom credits, the builder checks that the credits match the destination project's `contentNotice`. If the terms differ, review the rights before rebuilding and exporting a new pack. Earlier packs, projects without a notice and the original Lantern Basin demo retain the legacy credit format. Supply any missing attribution separately when sharing a legacy pack.

Changing a pause, drawing or layout does not consume new speech. A changed phrase, pronunciation or speed needs a new reading. A pack-only build fails on missing or altered takes. Use `--voice` with the original cache to generate edits, review the updated track and export a new pack. The same approved pack reproduces the same PCM across installations even when fresh synthesis varies between runtime versions or machines.
