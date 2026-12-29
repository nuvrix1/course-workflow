# Exercise diagrams

Run `python3 -B -m source.figures` from your copy of `examples/ece313/` to rebuild SVGs in `assets/figures/`.

The exercise field `"diagram": "u01-lamps"` selects `lamps()` in [u01.py](u01.py) and produces `u01-lamps.svg`. Each public function takes no arguments and returns a `Drawing`. Prefix helpers with `_`.

The docstring supplies the SVG title. Describe the values, labels and relationships needed to solve the problem in the `Drawing` description. Use that text for both `<desc>` and the image’s `alt` attribute.
