"""Sorting, conditioning, integration limits and dependence."""

from .drawing import BLUE, GRID, INK, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing


def order():
    """Two unlabeled arrivals"""
    d = Drawing(
        370,
        101,
        "The clock records two distinct arrival times, 0.2 and 0.7 hours. Neither mark identifies a customer.",
    )
    d.axis(20, 70, 343, [(x, value) for x, value in [(26, 0), (86, 0.2), (236, 0.7), (326, 1)]])
    for x, label in [(86, "Earlier"), (236, "Later")]:
        d.label(x, 18, label, BLUE, bold=True)
        d.line(x, 35, x, 67, BLUE)
        d.dot(x, 70, 5, BLUE)
    d.label(356, 69, "h")
    return d


def _square(alt, triangle=False, slope=False):
    d = Drawing(320, 222, alt)
    if triangle:
        d.area([(62, 190), (62, 30), (222, 30)], PALE, BLUE)
        d.line(62, 190, 222, 30, BLUE, 2)
    else:
        if slope:
            for offset in range(160):
                shade = "#" + "".join(
                    f"{round(a + (b - a) * (offset / 159) ** 2):02x}"
                    for a, b in zip((246, 250, 253), (114, 171, 211))
                )
                d.rect(62 + offset, 30, 1.1, 160, shade)
        d.rect(62, 30, 160, 160, "none" if slope else PALE, BLUE)
    d.axis(50, 190, 259, [(62, 0), (222, 1)])
    d.arrow(62, 196, 62, 8)
    d.line(58, 30, 66, 30)
    d.label(43, 30, 1)
    return d


def later():
    """Fixing the later arrival"""
    d = _square(
        "Horizontal axis X is the earlier time. Vertical axis Y is the later time. "
        "The support is above y = x in the unit square. A dashed line marks Y = 0.6.",
        triangle=True,
    )
    d.label(278, 190, "X", italic=True)
    d.label(86, 13, "Y", italic=True)
    d.label(193, 110, "y = x", BLUE)
    d.line(62, 94, 230, 94, RUST, 2.4, "6 4")
    d.label(32, 94, "0.6", RUST, bold=True)
    return d


def earlier():
    """Fixing the earlier arrival"""
    d = _square(
        "The support is above y = x in the unit square, with earlier time X horizontal and later time Y vertical. "
        "The dashed line fixes the earlier time at 0.8.",
        triangle=True,
    )
    d.label(278, 190, "X", italic=True)
    d.label(86, 13, "Y", italic=True)
    d.label(137, 145, "y = x", BLUE)
    d.line(190, 190, 190, 21, RUST, 2.4, "6 4")
    d.label(187, 209, "0.8", RUST, bold=True)
    return d


def diagonal():
    """Diagonal cut in the unit square"""
    d = _square(
        "The support is the unit square. A descending line x + y = 1.7 intersects the top and right boundaries."
    )
    d.label(278, 190, "x", italic=True)
    d.label(86, 13, "y", italic=True)
    d.line(155, 11, 247, 103, RUST, 2.5)
    d.label(265, 124, "x + y", RUST)
    d.label(265, 145, "= 1.7", RUST, bold=True)
    return d


def weighted():
    """Constant sums under a quadratic density"""
    d = _square(
        "The density 3x² increases from left to right on the unit square. "
        "Two parallel segments join the left and bottom edges at sum 0.5 and the top and right edges at sum 1.5.",
        slope=True,
    )
    d.label(278, 190, "x", italic=True)
    d.label(86, 13, "y", italic=True)
    d.line(62, 110, 142, 190, RUST, 2.8)
    d.line(142, 30, 222, 110, INK, 2.8, "6 4")
    d.label(97, 169, "0.5", RUST, 15, True)
    d.label(197, 55, "1.5", INK, 15, True)
    d.label(262, 96, "Joint", MUTED)
    d.label(262, 117, "density", MUTED)
    d.label(262, 141, "3x²", BLUE, bold=True)
    return d


def parabola():
    """Squared inputs"""
    d = Drawing(
        312,
        180,
        "A parabola runs from (−1,1) through (0,0) to (1,1). "
        "Two inputs at equal distances from zero have the same squared output.",
    )
    d.axis(14, 145, 284, [(40, "−1"), (150, 0), (260, 1)], "x")
    d.arrow(150, 149, 150, 9)
    d.label(167, 16, "y", italic=True)
    d.line(40, 35, 260, 35, GRID, 1.4, "4 5")
    d.label(133, 34, 1)
    d.path([(150 + i, 145 - i * i / 110) for i in range(-110, 111)], BLUE, 3.2)
    for x in [40, 260]:
        d.dot(x, 35, 4, BLUE)
    d.dot(150, 145, 4, TEAL)
    d.label(284, 65, "y = x²", BLUE)
    return d


def reflect():
    """Recalibrated readings"""
    d = Drawing(
        375,
        130,
        "Matched ticks for the original and recalibrated readings. "
        "X values 0, 1 and 2 correspond to 5, 3 and 1 on the second scale.",
    )
    for row, name, labels in [(0, "X", [0, 1, 2]), (1, "5 − 2X", [5, 3, 1])]:
        y = 36 + row * 58
        color = BLUE if not row else TEAL
        d.label(44, y, name, color, 17, True)
        d.line(89, y, 355, y, color, 2)
        for i, val in enumerate(labels):
            x = 114 + 108 * i
            d.line(x, y - 5, x, y + 5, color, 2.4)
            d.label(x, y + (-21 if not row else 21), val, color)
            if not row:
                d.line(x, 45, x, 85, GRID, 1.7, "4 4")
    return d


def practice():
    """A sum over rectangular support"""
    d = Drawing(
        365,
        188,
        "Uniform support from zero to two along x and zero to one along y. "
        "The dashed line has total 1.5 and continues outside the rectangle.",
    )
    d.rect(63, 52, 212, 106, PALE, BLUE)
    d.axis(44, 158, 317, [(63, 0), (169, 1), (275, 2)])
    d.arrow(63, 168, 63, 12)
    d.line(59, 52, 67, 52)
    d.label(46, 52, 1)
    d.label(338, 158, "x", italic=True)
    d.label(42, 15, "y", italic=True)
    d.line(82, 18, 232, 168, TEAL, 2, "6 4")
    d.label(221, 25, "x + y = 1.5", TEAL, bold=True)
    return d


def _rectangle(w, h, lines, alt):
    d = Drawing(352, 211, alt)
    span = 240 / w

    def x(u):
        return 58 + span * u

    def y(v):
        return 177 - span * v

    d.rect(x(0), y(h), span * w, span * h, PALE, BLUE)
    d.axis(35, y(0), 319, [(x(a), a) for a in range(w + 1)], "x")
    d.arrow(x(0), 183, x(0), 8)
    d.label(15, 15, "y", italic=True)
    for j in range(1, h + 1):
        d.line(x(0) - 4, y(j), x(0) + 4, y(j))
        d.label(38, y(j), j)
    for j, s in enumerate(lines):
        left = max(0, s - h) - 0.1
        right = min(w, s) + 0.1
        col = RUST if j else TEAL
        d.line(x(left), y(s - left), x(right), y(s - right), col, 2.8, "7 4" if j else "")
        d.line(115 + 105 * j, 23, 139 + 105 * j, 23, col, 2.8, "7 4" if j else "")
        d.label(149 + 105 * j, 23, "s = " + str(s), col, 16, True, "start")
    return d


def corner():
    """A sum near the upper corner"""
    return _rectangle(
        2,
        1,
        [2.75],
        "Rectangle from x = 0 to 2 and y = 0 to 1. The line x + y = 2.75 crosses its upper right corner.",
    )


def parallel():
    """Two lines of constant sum"""
    return _rectangle(
        2,
        1,
        [1.2, 1.8],
        "The solid line x + y = 1.2 and dashed line x + y = 1.8 cross the same two by one rectangle.",
    )


def larger():
    """Enlarged rectangular support"""
    return _rectangle(
        3,
        2,
        [],
        "The new uniform support is a rectangle three units wide and two units high. Both axes start at zero.",
    )


def band():
    """Narrow band of sums"""
    d = Drawing(
        348,
        202,
        "An enlarged band between x + y = 1.50 and x + y = 1.55. At the fixed x of 1 a vertical segment joins the two lines.",
    )
    # Equal units in x and y. This magnifies the band around (1, 0.5).
    d.area([(70, 54), (70, 19), (182, 131), (182, 166)], MINT)
    d.line(70, 19, 182, 131, TEAL, 2.5)
    d.line(70, 54, 182, 166, BLUE, 2.5)
    d.line(126, 110, 126, 75, RUST, 4)
    d.line(126, 171, 126, 110, MUTED, 1.4, "4 5")
    for y, text in [(75, "0.55"), (110, "0.50")]:
        d.line(52, y, 123, y, MUTED, 1.4, "4 4")
        d.label(26, y, text, MUTED, 15)
    d.label(126, 184, 1)
    d.arrow(48, 171, 199, 171)
    d.label(211, 171, "x", italic=True)
    d.arrow(48, 171, 48, 17)
    d.label(24, 17, "y", italic=True)
    d.line(201, 37, 229, 37, TEAL, 2.6)
    d.label(238, 37, "s = 1.55", TEAL, 16, True, "start")
    d.line(201, 73, 229, 73, BLUE, 2.6)
    d.label(238, 73, "s = 1.50", BLUE, 16, True, "start")
    d.arrow(209, 117, 132, 92, RUST)
    d.label(216, 126, "At x = 1", RUST, 16, True, "start")
    return d


def mirror():
    """Joint mass by row"""
    from .drawing import table

    return table(
        "Columns X equal to 1, 3, 5. At Y equal to 1 the masses are 0.1, 0.3, 0.1. At Y equal to 2 they are 0.2, 0.1, 0.2.",
        [("Y / X", "1", "3", "5"), ("1", "0.1", "0.3", "0.1"), ("2", "0.2", "0.1", "0.2")],
        heading=82,
        cell=76,
    )


def pairweights():
    """Covariances between outputs"""
    from .drawing import table

    return table(
        "Columns correspond to outputs B1, B2, B3. Covariances with A1 are 1, −2 and 2. Covariances with A2 are 3, 1 and 1.",
        [("Cov", "B₁", "B₂", "B₃"), ("A₁", "1", "−2", "2"), ("A₂", "3", "1", "1")],
        heading=78,
        cell=77,
    )


def links():
    """Two links in sequence"""
    d = Drawing(
        374,
        117,
        "First try link A until it works, with success probability two thirds on each try. Then try link B, with success probability one third.",
    )
    for x, name, p, fill, edge in [(6, "A", "2/3", PALE, BLUE), (218, "B", "1/3", MINT, TEAL)]:
        d.rect(x, 8, 150, 98, fill, edge, radius=4)
        d.label(x + 75, 31, "Link " + name, edge, 17, True)
        d.label(x + 75, 59, "Success", INK)
        d.label(x + 75, 86, p, edge, 18, True)
    d.arrow(163, 57, 211, 57)
    return d


def sixtries():
    """Six attempts across two links"""
    d = Drawing(
        367,
        118,
        "Six trial positions. On both links, each try succeeds independently with probability two fifths.",
    )
    d.label(183, 18, "Success chance per try", BLUE, 16, True)
    d.label(183, 44, "2/5 on each link", INK)
    for j in range(6):
        d.rect(12 + j * 58, 67, 52, 41, PALE, BLUE, radius=3)
        d.label(38 + j * 58, 88, j + 1, INK, 17)
    return d


def box():
    """Drawing tokens with replacement"""
    d = Drawing(
        375,
        134,
        "Six equally likely tokens. Three show 1, two show 2, one shows 4. Replace the first token before drawing the next.",
    )
    d.label(187, 18, "Two draws with replacement", INK, 16, True)
    d.path([(7, 49), (7, 122), (368, 122), (368, 49)], MUTED, 2)
    for i, k in enumerate([1, 1, 1, 2, 2, 4]):
        edge = {1: BLUE, 2: TEAL, 4: RUST}[k]
        x = 45 + 57 * i
        d.dot(x, 77, 22, PAPER, edge, 2)
        d.label(x, 77, k, edge, 19, True)
    return d


def noreplace():
    """Drawing tokens without replacement"""
    d = Drawing(
        364,
        130,
        "Three equally likely tokens labeled 0, 2 and 5. Draw twice without putting the first token back.",
    )
    d.label(182, 19, "Two draws without replacement", INK, 16, True)
    d.path([(49, 45), (49, 118), (315, 118), (315, 45)], MUTED, 2)
    for x, label in zip((103, 182, 261), (0, 2, 5)):
        d.dot(x, 76, 23, PALE, BLUE, 1.8)
        d.label(x, 76, label, BLUE, 19, True)
    return d


def balanced():
    """Densities above and below the diagonal"""
    d = Drawing(
        344,
        205,
        "The unit square has density two thirds above the diagonal and four thirds below. "
        "A horizontal cut at y equal to two thirds crosses the diagonal at x equal to two thirds.",
    )
    x, y, s = 69, 174, 153
    d.area([(x, y), (x, y - s), (x + s, y - s)], PALE, BLUE)
    d.area([(x, y), (x + s, y), (x + s, y - s)], MINT, TEAL)
    d.arrow(x, y, x, 7)
    d.label(x + 18, 11, "y", italic=True)
    d.axis(x - 5, y, 246, [(x, 0), (x + 102, "2/3"), (x + s, 1)], "x")
    d.label(x - 16, y - s, 1)
    d.label(x - 24, y - 102, "2/3", RUST, bold=True)
    d.line(x + 102, y - 102, x + 102, y, MUTED, 1.6, "3 4")
    d.line(x - 5, y - 102, x + s + 7, y - 102, RUST, 2.5, "6 5")
    d.label(283, y - 102, "Y = 2/3", RUST, bold=True)
    d.label(x + 42, y - 73, "2/3", BLUE, bold=True)
    d.label(x + 72, y - 26, "4/3", TEAL, bold=True)
    return d
