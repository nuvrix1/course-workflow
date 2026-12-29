# Narration

Courseflow generates speech on your CPU. The board and captions follow a 24 kHz, 16-bit mono WAV file.

## Set up the voice

Use Python 3.11–3.13. For a new project, run `python -B -m courseflow init ../project` first.

```sh
python -m pip install -r requirements-voice.txt
python -B -m courseflow assets ../assets
python -B -m courseflow build ../project ../site --voice ../assets --font ../assets
```

`assets` downloads the verified [voice and font](rights.md). Use `--only voice` or `--only font` for one. The English preset blends 35% `am_eric` and 65% `am_fenrir`.

## Write for the ear

Keep formulas on the board. In `say`, spell out numbers, grouping and units. For `14 − 2(t − 4)`, say “Begin with fourteen liters. Subtract two times the entire interval, t minus four.”

Split cues at natural pauses. Limit each cue to 85 words and 510 phoneme tokens. Set `speed` between 0.60 and 1.30.

```json
{
  "id": "variable",
  "label": "A changing quantity",
  "say": "Call the first time capital a. The deckhand checks the clock.",
  "pronounce": {"a": "/ˈA", "deckhand": "deck hand"},
  "speed": 0.78
}
```

Unknown words stop the build. Add a lowercase word to `pronounce` in the cue or course. Use familiar words or prefix [phonetic spelling](../courseflow/voice.py) with `/`. Overrides affect every occurrence in scope, so keep the variable *a* separate from the article *a*.

## Check timing

End a `predict` cue with a short question. Its last caption stays visible for at least five seconds. Mark the reveal event with `"answer": true` to keep the answer out of earlier captions.

For the starter lesson, inspect seconds 8–30.

```sh
python -B -m courseflow timeline ../site border turn --start 8 --end 30
python -B convert-course/scripts/cue_sheet.py ../site/media/border--turn.vtt
python -B -m courseflow check ../site
```

`lead_ms` measures how many milliseconds the caption precedes its trigger word. The model estimates word timing in 25 ms frames. Listen for pronunciation and check each reveal while playing and seeking.

For a `--strict` build, check these limits.

| Measure | Limit |
| --- | --- |
| Caption | At least 1.2 seconds and at most 18 characters per second |
| Speech (9+ words) | At most 182 words per minute |
| Audio | Peak up to −2 dB and loudness of at least −24 LUFS (target −20 LUFS) |

## Reuse approved readings

Set the public `contentNotice` in `course.json` before building. Include the author, source, license and any changes. Review the audio and `CREDITS.txt` before sharing.

```sh
python -B -m courseflow pack-takes ../.site.work ../readings.zip --font ../assets
python -B -m courseflow build ../project ../copy --takes ../readings.zip --strict
```

Custom credits must match the destination’s `contentNotice`. Supply any missing credits for older packs. Drawing and pause edits reuse recordings. For changed wording, pronunciation or speed, rebuild with `--voice`, listen again and export a new pack.
