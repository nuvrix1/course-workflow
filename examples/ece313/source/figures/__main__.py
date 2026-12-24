"""Build the independent exercise diagrams with python3 -B -m source.figures."""

from inspect import getdoc, getmembers, isfunction
from pathlib import Path

from . import u01, u02, u03, u04, u05, u06, u07, u08, u09, u10, u11

DEST = Path(__file__).resolve().parents[2] / "assets" / "figures"


def build():
    DEST.mkdir(parents=True, exist_ok=True)
    for unit in (u01, u02, u03, u04, u05, u06, u07, u08, u09, u10, u11):
        prefix = unit.__name__.split(".")[-1]
        for name, draw in getmembers(unit, isfunction):
            if name.startswith("_") or draw.__module__ != unit.__name__:
                continue
            title = getdoc(draw)
            diagram = draw()
            path = DEST / f"{prefix}-{name}.svg"
            if not title or not diagram.alt.strip():
                raise ValueError(f"Missing title or description in {path.name}")
            svg = diagram.svg(title).encode("utf-8")
            if not path.is_file() or path.read_bytes() != svg:
                path.write_bytes(svg)


if __name__ == "__main__":
    build()
