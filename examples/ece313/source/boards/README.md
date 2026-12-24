# Editing the probability animations

The course includes 127 silent H.264 animations. Each has an English WebVTT track, an opening illustration and a still of the final board. All timing comes from the text and drawing instructions. The renderer runs locally.

Run these commands from the repository root. Use Python 3.11 or later in a separate environment. Install FFmpeg with the `libx264` encoder on your path. The following package versions were tested with Python 3.13 and FFmpeg 6.1.1.

```sh
python3 -m pip install numpy==2.4.5 Pillow==12.2.0 matplotlib==3.10.9
python3 -B source/boards/render.py --output ../preview u03-tree
python3 -B source/posters.py --output ../preview u03-tree
```

Check `../preview/media/u03-tree.mp4` with its VTT track. The opening shows two routes for packets. At 22 seconds the next passage starts converting rates to expected counts out of 100. Compare the two previews under `../preview/assets/boards/`.

Omit `--output` on both commands to replace the corresponding media, timing files and posters in this course. Omit the clip names to process all units. Both commands accept `--jobs 4` for parallel builds. The renderer's `--text-only` option writes timing files and captions without encoding video. Rebuild the video and posters whenever timing, equations or drawings change. Regenerate the course pages after edits to keep the embedded captions, transcripts and links in sync.

## What to edit

- [films.json](../films.json) stores the ordered cues for each clip. `say` contains the caption text. `eq` holds the corresponding TeX, or an empty string. `art` selects a drawing. `pause` is the reading hold in seconds. Optional `step` labels group passages in longer examples.
- [motion/u03.py](motion/u03.py) demonstrates the timing notation. Scene names combine a clip slug and a one-based cue number. `show` aligns an equation with words from the caption. Its extra pairs identify phrases and the TeX portions they reveal. A leading `!` keeps a result on its own caption boundary. Keep these phrases and the fallback `trigger` in sync when editing text.
- [board.py](board.py) selects the drawing routine. Unit scenes live in `artNN.py`, the Unit 3 drawing functions, and `paths/`. The two sets of longer examples use `worked/` and `second/`. [equations.py](equations.py) lays out complete expressions before individual terms appear. Matplotlib supplies the typefaces.
- [render.py](render.py) allocates reading time by word length and punctuation. It lengthens passages as necessary for the gestures and equations to fit. Animation steps use a 50 ms grid. Unchanged images can last up to one second per encoded frame. The timing JSON gives the exact segment boundaries in milliseconds. Video encoders and font versions can produce different bytes across systems.
