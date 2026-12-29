# ECE 313 animations

From your copy of `examples/ece313/`, preview one clip with Python 3.11+ and FFmpeg (`libx264`). Use a separate Python environment.

```sh
python3 -m pip install numpy==2.4.5 Pillow==12.2.0 matplotlib==3.10.9
python3 -B source/boards/render.py --output ../preview u03-tree
python3 -B source/posters.py --output ../preview u03-tree
```

Check the MP4 and VTT in `../preview/media/` and both stills in `../preview/assets/boards/`. At 22 s the lesson switches from rates to counts out of 100.

- In [films.json](../films.json), set `say` for captions, `eq` for TeX, `art` for drawings and `pause` for reading time in seconds. Use `step` to group passages.
- In [motion/u03.py](motion/u03.py), `tree.3` means the third cue in `u03-tree`. The `show` function pairs caption phrases with equation terms. A leading `!` starts a new caption. Keep phrases and fallback `trigger` values aligned with the text.
- [board.py](board.py) selects drawings and [equations.py](equations.py) lays out the math. The renderer calculates timing from the text and movements.

Omit `--output ../preview` on both commands to update your copy. Pass `--text-only` to the renderer for captions and timing alone. Omit clip names to process all clips. [Rebuild the course](../../README.md) to update transcripts and links.
