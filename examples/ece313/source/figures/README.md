# Exercise diagrams

Predictions, checkpoints and guided practice use static SVGs. To rebuild
them in `assets/figures/`, run this command from the project root with
Python 3.8 or later.

```sh
python3 -B -m source.figures
```

The builder uses only the Python standard library. It writes each new or
changed drawing and leaves other files alone.

An exercise’s `diagram` value identifies its drawing. For example,
`u01-lamps` selects `lamps()` in `u01.py` and produces `u01-lamps.svg`.
Each public function in a unit takes no arguments and returns a `Drawing`.
Prefix helpers with an underscore to exclude them from the build.

Use the function docstring for the SVG title. Give the `Drawing` constructor
a description that conveys the information in the image, including numbers,
labels and relationships needed to reason through the question. The builder
stores this text in `<desc>`. Use it as the alternative text when embedding
the diagram with `<img>`.
