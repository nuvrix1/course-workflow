"""Likelihood supports, nested regions, report times and feasible cells."""

from .drawing import BLUE, GRID, INK, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing, table


def detect():
    """Density of voltage in two states"""
    d = Drawing(
        378,
        214,
        "Normal operation has constant density one half on 0 to 2 volts. "
        "The fault density increases linearly from 0 to 2 over the first volt and vanishes beyond 1.",
    )
    d.arrow(45, 173, 45, 9)
    d.axis(32, 173, 340, [(45 + 132 * t, t) for t in (0, 0.5, 1, 2)], "V")
    d.label(23, 35, 2)
    d.label(20, 138.5, "0.5")
    d.line(45, 35, 177, 35, GRID, 1.4, "4 5")
    d.line(111, 173, 111, 57, MUTED, 1.6, "4 4")
    d.line(45, 138.5, 309, 138.5, BLUE, 2.8)
    d.path([(45, 173), (177, 35)], RUST, 3)
    d.dot(177, 35, 4.5, RUST)
    d.line(177, 40, 177, 173, RUST, 1.4, "5 5")
    d.label(216, 32, "Fault", RUST, bold=True)
    d.label(257, 120, "Normal", BLUE, bold=True)
    return d


def alarm():
    """Expanded alarm region"""
    d = Drawing(
        362,
        136,
        "Every reading that triggered an alarm before also triggers one now. "
        "The expanded interval adds readings on its left and right.",
    )
    d.rect(166, 14, 92, 105, PALE)
    for i, (x1, x2, t, c) in enumerate([(166, 258, "Old", BLUE), (116, 308, "New", TEAL)]):
        y = 40 + i * 58
        d.label(39, y, t, c, bold=True)
        d.line(80, y, 341, y, GRID)
        d.line(x1, y, x2, y, c, 5)
        d.dot(x1, y, 5, c)
        d.dot(x2, y, 5, c)
    d.line(166, 47, 166, 93, MUTED, 1.4, "4 5")
    d.line(258, 47, 258, 93, MUTED, 1.4, "4 5")
    return d


def deadlines():
    """Increasing both deadlines"""
    d = Drawing(
        318,
        214,
        "Increasing both time limits moves the deadline corner up and to the right. "
        "The original and new rectangles have the same lower left origin.",
    )
    d.rect(50, 34, 210, 144, MINT)
    d.rect(50, 99, 114, 79, PALE)
    d.path([(50, 99), (164, 99), (164, 178)], BLUE, 2.4)
    d.path([(50, 34), (260, 34), (260, 178)], TEAL, 2.4, "6 5")
    d.dot(164, 99, 4, BLUE)
    d.dot(260, 34, 4, TEAL)
    d.label(123, 120, "Old", BLUE, bold=True)
    d.label(224, 56, "New", TEAL, bold=True)
    d.arrow(49, 185, 49, 10)
    d.label(26, 22, "Y", italic=True)
    d.arrow(41, 179, 287, 179)
    d.label(288, 197, "X", italic=True)
    d.label(31, 193, "0")
    return d


def _slots(count, rows):
    d = Drawing(
        385,
        rows * 23 + 89,
        f"Each row represents a possible number of blocks, starting at 1. "
        f"Each additional block adds {count} new defect positions. Higher rows continue in the same pattern.",
    )
    d.label(72, 15, "Blocks", MUTED, bold=True)
    d.label(244, 15, "Defect position", BLUE, bold=True)
    spacing = 282 / (count * rows)
    for j in range(count * rows):
        d.label(93 + (j + 0.5) * spacing, 42, j + 1, BLUE, 15)
    for i in range(rows):
        d.label(58, 68 + i * 23, i + 1)
        for j in range(count * (i + 1)):
            x = 93 + spacing * j
            y = 59 + i * 23
            d.rect(x, y, spacing - 2, 18, PALE, GRID, 1)
            if j % count == 0:
                d.line(x, y, x, y + 18, BLUE, 2)
    for j in [58, 101, 142, 184]:
        d.label(j, 69 + rows * 23, "⋮", MUTED)
    return d


def blocks():
    """Blocks with two defect positions each"""
    return _slots(2, 5)


def support():
    """Overlapping voltage ranges"""
    d = Drawing(
        382,
        194,
        "Normal operation is uniform from 0 to 3 volts at height 1/3. "
        "Fault operation is uniform from 1 to 2 volts at height 1. A dashed guide marks 2.5 volts.",
    )
    d.axis(28, 158, 344, [(50 + 90 * i, i) for i in (0, 1, 2, 2.5, 3)], "V")
    d.arrow(50, 159, 50, 9)
    d.line(50, 118, 320, 118, BLUE, 3)
    d.line(50, 38, 140, 38, GRID, 1.5, "4 4")
    d.path([(140, 158), (140, 38), (230, 38), (230, 158)], RUST, 2.5)
    d.label(185, 18, "Fault", RUST, bold=True)
    d.label(94, 99, "Normal", BLUE, 15, True)
    d.line(275, 158, 275, 28, MUTED, 1.6, "4 4")
    d.label(21, 38, 1)
    d.label(21, 118, "1/3")
    return d


def reports():
    """On-time report probabilities"""
    return table(
        "On-time probabilities are 0.8 for A, 0.7 for B and 0.6 for both. "
        "These are overlapping events.",
        [("On time", "A", "B", "Both"), ("Probability", "0.8", "0.7", "0.6")],
        heading=131,
        cell=72,
    )


def corners():
    """Cumulative probabilities at four corners"""
    d = Drawing(
        331,
        198,
        "Corner CDF values are 0.1 at lower left, 0.5 at upper left, 0.4 at lower right "
        "and 0.7 at upper right. The interior is shaded.",
    )
    d.arrow(24, 174, 303, 174)
    d.arrow(33, 184, 33, 9)
    d.label(13, 21, "y", italic=True)
    d.label(317, 175, "x", italic=True)
    d.rect(100, 42, 150, 90, PALE, BLUE, 1.8)
    for i, (x, y, t) in enumerate(
        [(100, 42, "0.5"), (250, 42, "0.7"), (100, 132, "0.1"), (250, 132, "0.4")]
    ):
        d.dot(x, y, 5, BLUE)
        d.label(x, y + (-22 if i < 2 else 21), t, BLUE, bold=True)
    return d


def column():
    """Blocks with three defect positions each"""
    return _slots(3, 4)


def practice():
    """Joint outcomes of two binary variables"""
    d = Drawing(
        353,
        170,
        "Four possible joint outcomes in a two by two table. Each cell is labeled by its X and Y values.",
    )
    d.label(60, 93, "X", BLUE, 18, True)
    d.label(223, 16, "Y", TEAL, 18, True)
    for j in range(2):
        d.label(173 + 100 * j, 43, j, TEAL, bold=True)
        d.label(104, 80 + 49 * j, j, BLUE, bold=True)
        for k in range(2):
            d.rect(124 + 100 * k, 55 + 49 * j, 100, 49, PAPER, GRID)
            d.label(174 + 100 * k, 80 + 49 * j, f"({j}, {k})", INK)
    return d


def new_counts():
    """Joint cumulative probabilities"""
    return table(
        "Cumulative probabilities are 0.15 at (0,0), 0.35 at (0,1), 0.55 at (1,0) and one at (1,1).",
        [["F(x, y)", "y = 0", "y = 1"], ["x = 0", "0.15", "0.35"], ["x = 1", "0.55", "1"]],
        99,
        90,
    )


def paint():
    """Intersecting row and column events"""
    d = Drawing(
        256,
        171,
        "In a two by two table, the horizontal band covers X = 0 and the vertical band covers Y = 0. A solid border identifies the row and a dashed border identifies the column.",
    )
    for j in range(2):
        d.label(113 + 73 * j, 21, f"Y = {j}", TEAL, 16, True)
        d.label(36, 68 + 54 * j, f"X = {j}", BLUE, 16, True)
        for k in range(2):
            d.rect(
                77 + 73 * k,
                41 + 54 * j,
                73,
                54,
                PALE if j == 0 else MINT if k == 0 else PAPER,
                GRID,
                1,
            )
    d.rect(77, 41, 146, 54, "none", BLUE, 2.8)
    d.path([(81, 44), (145, 44), (145, 146), (81, 146), (81, 44)], TEAL, 2.6, "6 4")
    return d


def fixed_margins():
    """Fixed row and column totals"""
    return table(
        "A joint mass table with empty cells. Row totals for X are 0.35 and 0.65. Column totals for Y are 0.55 and 0.45.",
        [
            ["Mass", "Y = 0", "Y = 1", "Total"],
            ["X = 0", "?", "?", "0.35"],
            ["X = 1", "?", "?", "0.65"],
            ["Total", "0.55", "0.45", "1"],
        ],
        84,
        78,
    )


def _comparison(revised):
    alt = (
        "From zero to one, the density under normal operation rises linearly from zero to two. "
        "The dashed fault density rises quadratically from zero to three."
        if revised
        else "From zero to one, the density under normal operation is flat at one. "
        "The dashed fault density falls linearly from two to zero."
    )
    d = Drawing(362, 218, alt)
    d.arrow(39, 176, 39, 6)
    d.axis(27, 176, 337, [(39, 0), (308, 1)], "x")

    def value(z):
        return 176 - (49 if revised else 71) * z

    for t in range(1, 4 if revised else 3):
        d.line(36, value(t), 308, value(t), GRID, 1, "5 6")
        d.label(20, value(t), t, MUTED)
    for i, (name, color) in enumerate([("Normal", BLUE), ("Fault", TEAL)]):
        fun = (
            [lambda x: 2 * x, lambda x: 3 * x * x]
            if revised
            else [lambda x: 1, lambda x: 2 - 2 * x]
        )[i]
        d.path(
            [(39 + 269 * j / 100, value(fun(j / 100))) for j in range(101)],
            color,
            3,
            "8 5" if i else "",
        )
        if revised:
            x, y = [(126, 110), (200, 155)][i]
        else:
            x, y = [(261, 82), (103, 17)][i]
        d.label(x, y, name, color, 16, True)
    return d


def pressure():
    """Flat and decreasing pressure densities"""
    return _comparison(False)


def upper():
    """Two increasing pressure densities"""
    return _comparison(True)
