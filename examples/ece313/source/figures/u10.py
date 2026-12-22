"""Estimators and prediction from one observation."""

from .drawing import BLUE, GRID, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing, table


def error():
    """Target standard error"""
    return table(
        "Twenty-five independent readings give standard error two grams. "
        "The target standard error is one gram with the same instrument.",
        [("Readings", 25, "?"), ("Standard error", "2 g", "1 g")],
        heading=164,
        cell=84,
        head=False,
    )


def center():
    """Observed reading and population mean"""
    d = Drawing(
        362,
        112,
        "A single observed reading and the known population mean are marked on a number line. "
        "Their distance changes from sample to sample.",
    )
    d.axis(14, 85, 344, [])
    for x, txt, c in [(92, "Known mean", TEAL), (273, "Observation", BLUE)]:
        d.label(x, 19, txt, c, bold=True)
        d.line(x, 36, x, 85, c, 1.8)
        d.dot(x, 85, 5, c)
    d.arrow(176, 57, 97, 57, MUTED)
    d.arrow(176, 57, 268, 57, MUTED)
    return d


def _deliveries(earlier):
    given = (
        "The earlier arrival is fixed at four minutes."
        if earlier
        else "The later arrival is fixed at four minutes."
    )
    d = Drawing(
        308,
        222,
        "The ordered arrivals occupy the triangle above the diagonal. The horizontal axis records "
        "the earlier time. The vertical axis records the later time. " + given,
    )
    d.area([(73, 25), (73, 175), (223, 25)], PALE, BLUE)
    d.arrow(73, 182, 73, 9)
    d.axis(61, 175, 259, [(73, 0), (173, 4), (223, 6)])
    d.label(224, 210, "Earlier", MUTED)
    d.label(34, 51, "Later", MUTED)
    d.label(54, 25, 6)
    d.label(54, 75, 4)
    d.line(69, 75, 77, 75)
    if earlier:
        d.line(173, 175, 173, 15, RUST, 2.6, "6 4")
    else:
        d.line(73, 75, 239, 75, RUST, 2.6, "6 4")
    return d


def first():
    """Fixing the first delivery time"""
    return _deliveries(True)


def last():
    """Fixing the last delivery time"""
    return _deliveries(False)


def trend():
    """Positive and negative correlation"""
    d = Drawing(
        376,
        162,
        "In the second graph the cloud is reflected vertically. Both variables retain the same variance. "
        "The two correlations are +0.7 and −0.7.",
    )
    # Orthogonal centered arrays with equal norm, scaled to correlation 0.7.
    from math import cos, pi, sin, sqrt

    for i, sign in enumerate((1, -1)):
        origin = 92 + 192 * i
        d.arrow(origin - 70, 73, origin + 77, 73, GRID)
        d.arrow(origin, 135, origin, 9, GRID)
        for angle in [pi * t / 10 for t in range(20)]:
            x = cos(angle)
            y = 0.7 * x + sqrt(1 - 0.7**2) * sin(3 * angle)
            d.dot(origin + x * 59, 73 - y * 41 * sign, 3.6, BLUE if not i else TEAL)
        d.label(
            origin,
            149,
            "ρ = " + ("+0.7" if sign == 1 else "−0.7"),
            BLUE if not i else TEAL,
            17,
            True,
        )
    return d


def copies():
    """Averaging copies of one observation"""
    d = Drawing(
        362,
        159,
        "One measured X feeds four records of the same X. Their equally weighted average is the output.",
    )
    for i in range(4):
        y = 21 + 39 * i
        d.path([(67, 80), (85, 80), (85, y), (121, y)], BLUE, 1.4)
        d.path([(184, y), (222, y), (222, 80), (241, 80)], TEAL, 1.4)
        d.rect(121, y - 15, 63, 30, PALE, BLUE, radius=3)
        d.label(152, y, "X", BLUE, bold=True)
    d.arrow(241, 80, 258, 80, TEAL)
    d.label(47, 80, "X", BLUE, 20, True)
    d.rect(259, 60, 98, 40, MINT, TEAL, radius=4)
    d.label(308, 80, "Average", TEAL, bold=True)
    return d


def mse():
    """Bias and variance of two estimators"""
    return table(
        "Estimator A has zero bias and variance 9. Estimator B has bias 3 and variance 4.",
        [("Rule", "Bias", "Variance"), ("A", 0, 9), ("B", 3, 4)],
        heading=78,
        cell=115,
    )


def magnitude():
    """Inputs of equal magnitude"""
    d = Drawing(
        321,
        186,
        "The graph y equals absolute x for x from −3 to 3. Each positive height below three "
        "has two possible horizontal positions.",
    )
    d.axis(9, 151, 296, [(38, "−3"), (155, 0), (272, 3)], "x")
    d.arrow(155, 151, 155, 8)
    d.label(171, 19, "y", italic=True)
    d.line(38, 34, 272, 34, GRID, 1.5, "4 5")
    d.label(140, 22, 3)
    d.path([(38, 34), (155, 151), (272, 34)], BLUE, 3.2)
    d.dot(38, 34, 4, BLUE)
    d.dot(272, 34, 4, BLUE)
    return d


def practice():
    """Signal plus independent noise"""
    d = Drawing(
        365,
        142,
        "Independent signal Y with variance 3 and noise N with variance 1 add to form the measurement X.",
    )
    for i, (name, col) in enumerate([("Var(Y) = 3", BLUE), ("Var(N) = 1", TEAL)]):
        y = 37 + i * 68
        d.rect(8, y - 24, 145, 48, MINT if i else PALE, col, radius=5)
        d.label(80, y, name, col, 16, True)
        d.arrow(156, y, 211, 70 + (2 * i - 1) * 8, col)
    d.dot(232, 71, 20, PAPER, MUTED)
    d.label(232, 71, "+", MUTED, 22, True)
    d.arrow(252, 71, 304, 71)
    d.label(330, 70, "X", size=21, bold=True)
    return d


def pair():
    """Two noisy measurements"""
    d = Drawing(
        367,
        163,
        "Y enters two sums. Independent noises N1 and N2 enter one each. X1 and X2 are averaged.",
    )
    d.rect(6, 58, 52, 48, PALE, BLUE, radius=5)
    d.label(32, 82, "Y", BLUE, 19, True)
    for i, (noise, reading, y) in enumerate([("N₁", "X₁", 43), ("N₂", "X₂", 121)]):
        d.rect(83, y - 26, 52, 41, MINT, TEAL, radius=4)
        d.label(109, y - 5, noise, TEAL, 17, True)
        d.arrow(136, y - 5, 158, y - 5, TEAL)
        d.path([(58, 82), (145, 82)], BLUE, 2)
        d.arrow(145, 82, 173, y + (1 if i == 0 else -1) * 16, BLUE)
        d.dot(178, y - 5, 18, PAPER, MUTED)
        d.label(178, y - 5, "+", MUTED, 21, True)
        d.arrow(196, y - 5, 221, y - 5)
        d.label(242, y - 5, reading, BLUE, 17, True)
        d.arrow(262, y - 5, 292, 82 + (2 * i - 1) * 13, MUTED)
    d.rect(293, 58, 70, 48, PALE, BLUE, radius=5)
    d.label(328, 82, "Mean", BLUE, 16, True)
    return d


def products():
    """Four possible pairs of signs"""
    from .drawing import table

    return table(
        "Each row is one equally likely pair of signs. The first sign varies across the rows as plus, plus, minus, minus. The second varies as plus, minus, plus, minus.",
        [["First", "Second"], ["+1", "+1"], ["+1", "−1"], ["−1", "+1"], ["−1", "−1"]],
        92,
        106,
        30,
    )


def strong_noise():
    """Increasing the noise variance"""
    return table(
        "The first reading combined signal variance 3 and noise variance 1. For the new reading, only the noise variance changes, to 2.",
        [["Variance", "Signal", "Noise"], ["First", "3", "1"], ["New", "3", "2"]],
        113,
        93,
    )


def routes():
    """Transit times of four trips"""
    return table(
        "Transit times are 4, 5, 8 and 11 minutes on four independent trips.",
        [("Trip", 1, 2, 3, 4), ("Minutes", 4, 5, 8, 11)],
        heading=95,
        cell=59,
    )


def standard():
    """Five readings and a known mean"""
    d = Drawing(
        357,
        141,
        "The known population mean is marked at 12 degrees. "
        "Readings are 10, 11, 11, 12 and 13 degrees.",
    )
    d.axis(14, 96, 342, [(56 + 80 * i, 10 + i) for i in range(4)])
    for i, j in [(0, 0), (1, 0), (1, 1), (2, 0), (3, 0)]:
        d.dot(56 + 80 * i, 75 - 19 * j, 7, BLUE)
    d.label(216, 15, "Known mean", TEAL, 16, True)
    d.arrow(216, 30, 216, 60, TEAL)
    return d


def _support(end, alt, tilted):
    d = Drawing(382, 220, alt)
    if tilted:
        # Shade by the supplied density without marking the conditional slice.
        for j in range(60):
            x = 44 + 4 * j
            d.area(
                [(x, 166), (x, 166 - j * 2.3), (x + 4, 166 - (j + 1) * 2.3), (x + 4, 166)],
                "#%02x%02x%02x" % (231 - 3 * j, 246 - 2 * j, 255 - j),
            )
    else:
        d.area([(44, 166), (284, 28), (284, 166)], PALE)
    d.path([(44, 166), (284, 28), (284, 166)], BLUE, 2)
    d.axis(23, 166, 312, [(44 + i * 240 / end, i) for i in range(end + 1)], "x", 20)
    d.arrow(44, 179, 44, 8)
    d.label(12, 12, "y", italic=True)
    for j in range(1, end + 1):
        y = 166 - 138 * j / end
        d.line(40, y, 48, y)
        d.label(24, y, j)
    if not tilted:
        d.label(206, 125, "1/8", BLUE, 19, True)
        d.label(96, 14, "Earlier", TEAL, bold=True)
        d.label(341, 190, "Later", TEAL, bold=True)
    else:
        d.label(126, 38, "Density", BLUE, bold=True)
        d.label(126, 62, "x/9", BLUE, 18, True)
    return d


def signals():
    """Constant density over triangular support"""
    return _support(
        4,
        "The horizontal coordinate x is the later time. The vertical coordinate y is earlier. The joint density is constant at one eighth below the diagonal in a four-second square.",
        False,
    )


def rising():
    """Rising density over triangular support"""
    return _support(
        3,
        "The triangular support lies below y equals x and ends at x equals three. Inside it the density increases from left to right as x divided by nine.",
        True,
    )


def intercept():
    """A line and the point of means"""
    d = Drawing(
        379,
        177,
        "The point of means has coordinates 4 and 7. The adjustable line has slope minus one half and unknown intercept b.",
    )
    d.arrow(47, 143, 47, 9)
    d.label(26, 13, "y", italic=True)
    d.axis(41, 143, 218, [(47, 0), (127, 4)], "x")
    d.line(47, 59, 127, 59, MUTED, 1.6, "4 4")
    d.line(127, 59, 127, 143, MUTED, 1.6, "4 4")
    d.dot(127, 59, 5, BLUE)
    d.label(32, 59, 7)
    d.label(129, 30, "Means", BLUE, bold=True)
    d.rect(239, 48, 130, 66, PALE, GRID, radius=3)
    d.label(304, 80, "y = b − x/2", BLUE, 17, True)
    return d
