"""Small, self-contained SVGs for probability questions and printed work."""

from html import escape
from math import atan2, cos, sin

INK = "#142f49"
BLUE = "#1665a0"
TEAL = "#006f65"
RUST = "#ac401b"
MUTED = "#475f74"
GRID = "#a8bdcb"
PALE = "#dbeaf7"
MINT = "#c8e9df"
PEACH = "#f9e1ce"
PAPER = "#ffffff"


def points(coords):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)


class Drawing:
    def __init__(self, width, height, alt):
        self.w = width
        self.h = height
        self.alt = alt
        self.nodes = []

    def line(self, x, y, a, b, color=INK, weight=1.7, dash=""):
        self.path([(x, y), (a, b)], color, weight, dash)

    def path(self, coords, color=INK, weight=1.7, dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        self.nodes.append(
            f'<polyline points="{points(coords)}" fill="none" stroke="{color}"'
            f' stroke-width="{weight}"{pattern}/>'
        )

    def area(self, coords, fill=PALE, edge="none", weight=1.5):
        self.nodes.append(
            f'<polygon points="{points(coords)}" fill="{fill}" stroke="{edge}" stroke-width="{weight}"/>'
        )

    def dot(self, x, y, r=4, color=BLUE, edge="none", weight=1.8):
        self.nodes.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}" stroke="{edge}" stroke-width="{weight}"/>'
        )

    def rect(self, x, y, w, h, fill=PALE, edge="none", weight=1.4, radius=0):
        self.nodes.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{radius}" '
            f'fill="{fill}" stroke="{edge}" stroke-width="{weight}"/>'
        )

    def label(self, x, y, value, color=INK, size=16, bold=False, anchor="middle", italic=False):
        # Use a real baseline so the positions also hold in print renderers.
        weight = "bold" if bold else "normal"
        style = ' font-style="italic"' if italic else ""
        self.nodes.append(
            f'<text x="{x:.2f}" y="{y + 0.34 * size:.2f}" fill="{color}"'
            f' font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{style}>'
            f"{escape(str(value))}</text>"
        )

    def arrow(self, x, y, a, b, color=INK, weight=1.7, size=7, dash=""):
        angle = atan2(b - y, a - x)
        c, s = cos(angle), sin(angle)
        self.line(x, y, a - size * c * 0.7, b - size * s * 0.7, color, weight, dash)
        p, q = a - size * c, b - size * s
        self.area(
            [
                (a, b),
                (p - size * s * 0.5, q + size * c * 0.5),
                (p + size * s * 0.5, q - size * c * 0.5),
            ],
            color,
        )

    def axis(self, x, y, end, ticks, name="", label_gap=17, color=INK):
        self.arrow(x, y, end, y, color)
        for pos, text in ticks:
            self.line(pos, y - 4, pos, y + 4, color, 1.5)
            if text != "":
                self.label(pos, y + label_gap, text, color)
        if name:
            self.label(end + 12, y, name, color, italic=True)

    def svg(self, title):
        """Give the whole diagram one accessible name and a detailed text alternative."""
        return "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}"'
                f' viewBox="0 0 {self.w} {self.h}" font-family="DejaVu Sans, Arial, sans-serif"'
                ' stroke-linecap="round" stroke-linejoin="round" role="img"'
                ' aria-labelledby="name" aria-describedby="details">',
                f'<title id="name">{escape(title)}</title>',
                f'<desc id="details">{escape(self.alt)}</desc>',
                *self.nodes,
                "</svg>",
                "",
            ]
        )


def table(alt, rows, heading=93, cell=66, height=36, head=True):
    """Small table of given values. Keep numeric columns aligned."""
    cols = len(rows[0]) - 1
    d = Drawing(heading + cell * cols + 12, height * len(rows) + 12, alt)
    for j, row in enumerate(rows):
        assert len(row) == cols + 1
        y = 6 + j * height
        for i, text in enumerate(row):
            x = 6 + heading + cell * (i - 1) if i else 6
            w = cell if i else heading
            key = not i or (not j and head)
            d.rect(x, y, w, height, PALE if key else PAPER, GRID, 1)
            if text != "":
                d.label(x + w / 2, y + height / 2, text, BLUE if key else INK, 16, key)
    return d
