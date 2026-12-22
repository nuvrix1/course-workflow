# Redraw a lesson

The site includes 133 silent MP4 animations and their WebVTT tracks. The renderer needs only the files under `source/` and local drawing and encoding tools. It makes no network requests.

Run these commands at the repository root. Use Python 3.11 or later and install FFmpeg with the `libx264` encoder on your path. The versions tested here were Python 3.13, Pillow 12.2.0, Matplotlib 3.10.9 and FFmpeg 6.1.1. Install the Python packages in a separate environment.

```sh
python3 -m pip install Pillow==12.2.0 matplotlib==3.10.9
python3 -B source/boards/render.py --output ../preview u11-overview
```

Inspect the MP4 and VTT in the preview directory. The first scene draws the positive pulse over 0–1 s and the negative pulse over 2–3 s. At 52 s, the highlighted window spans 1.5–2.5 s. Its only overlap with nonzero values lies below the axis.

Omit `--output` to replace the corresponding files in `media/`. Omit the clip names to redraw the whole course. Add `--captions-only` to update just the VTT files with the Python standard library. Rebuild the course pages after changing teaching text, captions or times.

After replacing an animation in `media/`, regenerate its player poster and printable illustration with `python3 -B source/posters.py u11-overview`. The [image generator](../posters.py) uses FFmpeg with the libwebp encoder to extract two frames from the silent video. Omit the clip name to update all 266 images.

## How an animation works

1. [films.json](../films.json) holds each clip's ordered cues. Each cue has a label, a board expression and lines of text. [formulas.json](formulas.json) maps mathematical labels to TeX. Other labels appear as plain text.
2. [The timeline](../timings/u11-overview.json) pairs one stage with each cue. Times are absolute milliseconds from the start of that clip. Consecutive stages meet on a 40 ms frame boundary. Each row of `word_starts_ms` has one timestamp per whitespace-separated word in the corresponding line. Keep `line_starts_ms` aligned to the first word and `speech_end_ms` equal to the last `line_ends_ms` value. This field marks the start of the final reading pause.
3. `board_line` selects the line for a single equation. For a multi-part reveal, `board_parts` selects lines and `board_words` selects word positions. Both use zero-based indices. `diagram_words` selects discrete diagram changes. Animated steps can use `motion_stops` and `motion_words`. The renderer recalculates diagram and equation times from these positions.
4. [board.py](board.py) combines the drawings and equations. [lesson_boards.py](lesson_boards.py) draws named scenes. The circuit, AC, signal and systems modules draw scenes selected by clip name. The typefaces come from the installed Matplotlib package. Rebuilding on another platform can change font metrics and encoded bytes. Check the alignment of labels, highlights and underlines when changing formulas or tools.
