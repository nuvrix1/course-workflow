# ECE 210 animations

From your copy of `examples/ece210/`, preview one clip with Python 3.11+ and FFmpeg (`libx264` and `libwebp`). Use a separate Python environment.

```sh
python3 -m pip install Pillow==12.2.0 matplotlib==3.10.9
python3 -B source/boards/render.py --output ../preview u11-overview
```

Check the MP4 and VTT in `../preview/`. At 52 s the window should overlap only the negative pulse.

- Edit cues in [films.json](../films.json), TeX in [formulas.json](formulas.json) and drawings through [board.py](board.py).
- Give each cue one [timing stage](../timings/u11-overview.json). Use milliseconds from the start of the clip and join stages on 40 ms boundaries.
- In `word_starts_ms`, give each line one timestamp per word. Match `line_starts_ms` to the first words and `speech_end_ms` to the last line’s end.
- Select equation lines with `board_line` or `board_parts`. Count lines and words from zero. Use `board_words` for reveals, `diagram_words` for stills and `motion_stops` with `motion_words` for movement.

Omit `--output ../preview` to update `media/`. Add `--captions-only` to skip video. After changing video, run `python3 -B source/posters.py u11-overview`. Omit clip names to process all clips. [Rebuild the course](../../README.md) to update transcripts and links.
