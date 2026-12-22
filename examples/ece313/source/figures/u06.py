"""Lengths, survival, counts and tails."""

from math import exp
from statistics import NormalDist

from .drawing import BLUE, GRID, INK, MINT, MUTED, PALE, PAPER, PEACH, RUST, TEAL, Drawing


def area():
    """Uniform density over a short interval"""
    d = Drawing(
        346,
        157,
        "A flat density of unknown height covers the first quarter of a second. "
        "It is zero for all other times.",
    )
    d.axis(22, 116, 308, [(56, "0"), (177, "1/4"), (298, "1/2")], "s", 20)
    d.arrow(56, 117, 56, 11)
    d.rect(57, 36, 120, 79, PALE)
    d.path([(56, 36), (177, 36), (177, 116), (292, 116)], BLUE, 2.7)
    d.label(32, 36, "?", BLUE, 18, True)
    d.label(117, 75, "Area 1", BLUE, bold=True)
    d.label(243, 70, "Height 0", MUTED)
    return d


def medians():
    """Two successive median waits"""
    d = Drawing(
        380,
        125,
        "Successive intervals each have duration m. The wait has already exceeded the first mark m. "
        "The target is 2m.",
    )
    d.axis(12, 88, 365, [(29, 0), (183, "m"), (337, "2m")])
    for i, (text, col) in enumerate([("Elapsed", BLUE), ("Additional", TEAL)]):
        x = 29 + 154 * i
        d.rect(x, 37, 154, 44, PALE if not i else MINT, col)
        d.label(x + 77, 59, text, col, 16, True)
    d.label(183, 15, "Median", MUTED)
    return d


def noon():
    """Time of the fourth arrival"""
    d = Drawing(
        394,
        125,
        "Noon is marked on the time axis. The fourth arrival is strictly to the right of noon. "
        "Earlier arrivals are unmarked.",
    )
    d.arrow(15, 70, 379, 70)
    d.line(190, 33, 190, 96, MUTED, 2, "5 4")
    d.label(190, 112, "Noon")
    d.label(92, 44, "Count?", BLUE, bold=True)
    d.dot(293, 70, 6, RUST)
    d.line(293, 70, 293, 36, RUST, 2)
    d.label(293, 18, "Arrival 4", RUST, bold=True)
    return d


def negative():
    """Negative scaling of an interval"""
    d = Drawing(
        365,
        137,
        "Input X lies strictly between zero and two. Both ends pass through the rule Y = −3X. "
        "The end values of Y are left blank.",
    )
    d.label(34, 36, "X", BLUE, 18, True)
    d.line(92, 36, 301, 36, BLUE, 4)
    for x, t in [(92, 0), (301, 2)]:
        d.dot(x, 36, 5, PAPER, BLUE, 2.3)
        d.label(x, 13, t)
        d.arrow(x, 51, x, 95, MUTED)
        d.label(x, 113, "?", TEAL, 18, True)
    d.label(197, 76, "× (−3)", INK, 17, True)
    d.label(34, 113, "Y", TEAL, 18, True)
    return d


def remaining():
    """Waiting midway through an interval"""
    d = Drawing(
        362,
        139,
        "The original interval runs from minute 3 to minute 7. Minute 5 lies at its midpoint. "
        "No arrival has occurred up to that mark.",
    )
    d.rect(29, 58, 152, 33, PALE)
    d.rect(181, 58, 152, 33, MINT)
    d.axis(12, 93, 352, [(29 + 76 * j, j + 3) for j in range(5)])
    d.line(181, 16, 181, 98, RUST, 2, "5 4")
    d.label(103, 38, "No arrival", RUST, bold=True)
    d.label(257, 38, "Remaining", TEAL, bold=True)
    d.label(296, 130, "minutes", MUTED, 14)
    return d


def hit():
    """Hits over four minutes"""
    d = Drawing(
        368,
        122,
        "The four-minute observation interval is divided into four equal minutes. "
        "The total hit count is known. The positions are unknown.",
    )
    d.path([(27, 40), (27, 32), (335, 32), (335, 40)], MUTED)
    d.label(181, 14, "Fixed total count", MUTED)
    for i in range(4):
        d.rect(27 + 77 * i, 48, 77, 34, MINT if i == 0 else PALE, TEAL if i == 0 else BLUE)
    d.axis(14, 86, 354, [(27 + 77 * i, i) for i in range(5)])
    return d


def tails():
    """Two tails of a standard normal curve"""
    c = NormalDist().inv_cdf(0.95)
    d = Drawing(
        378,
        168,
        "A standard normal curve with the two symmetric tails shaded, "
        "one below −c and one above c. The total shaded probability is 0.10.",
    )

    def curve(z):
        return (189 + 50 * z, 130 - 108 * exp(-z * z / 2))

    for sign in (-1, 1):
        x, y = curve(sign * c)
        d.area(
            [(x, 130)]
            + [curve(sign * (c + (3.35 - c) * i / 90)) for i in range(91)]
            + [(curve(sign * 3.35)[0], 130)],
            PEACH,
        )
        d.line(x, 130, x, y, RUST, 2)
        d.label(189 + sign * 136, 68, "Alarm", RUST, bold=True)
        d.arrow(189 + sign * 136, 83, 189 + sign * 104, 117, RUST, 1.6)
    d.path([curve(i / 50) for i in range(-168, 169)], BLUE, 2.5)
    d.line(189, 22, 189, 130, GRID, 1.5, "4 5")
    d.axis(11, 130, 360, [(189 - 50 * c, "−c"), (189, 0), (189 + 50 * c, "c")])
    return d


def practice():
    """Sensor survival timeline"""
    d = Drawing(
        366,
        136,
        "A survival timeline with the sensor known to work at one hour. "
        "The additional half hour ends at 1.5 hours.",
    )
    d.axis(15, 104, 335, [(25, 0), (163, 1), (232, "1.5"), (301, 2)], "h")
    d.line(25, 79, 163, 79, BLUE, 6)
    d.line(163, 79, 232, 79, TEAL, 3, "5 5")
    for x in (25, 163, 232):
        d.line(x, 70, x, 94, BLUE)
    d.label(92, 46, "Working", BLUE, bold=True)
    d.label(230, 26, "Another 0.5 h?", TEAL, bold=True)
    d.arrow(226, 42, 200, 69, TEAL)
    return d


def late_sensor():
    """Sensor lifetime near its upper limit"""
    d = Drawing(
        362,
        148,
        "The uniform lifetime ranges from zero to two hours. The sensor is known to work at hour 1.75. A new half hour is requested.",
    )
    d.axis(18, 115, 334, [(30, 0), (160, 1), (257.5, "1.75"), (290, 2)], "h")
    d.rect(30, 76, 260, 36, PALE, BLUE)
    d.label(109, 94, "Uniform", BLUE, bold=True)
    d.line(257.5, 63, 257.5, 115, TEAL, 3)
    d.path([(257.5, 54), (257.5, 39), (322.5, 39), (322.5, 54)], TEAL, 2)
    d.label(290, 18, "0.5 h", TEAL, bold=True)
    return d


def median_sensor():
    """Median lifetime and target time"""
    d = Drawing(
        366,
        140,
        "The median lifetime is four hours. The sensor has lasted six hours and the target is fourteen hours.",
    )
    d.axis(15, 102, 338, [(25, 0), (109, 4), (151, 6), (319, 14)], "h")
    d.line(25, 81, 151, 81, TEAL, 5)
    d.line(151, 81, 319, 81, TEAL, 3, "4 4")
    d.line(109, 42, 109, 100, BLUE, 2)
    d.label(109, 24, "Median", BLUE, bold=True)
    d.label(199, 49, "Working", TEAL, bold=True)
    d.arrow(155, 55, 151, 75, TEAL)
    d.label(295, 49, "Target", MUTED, bold=True)
    d.arrow(315, 55, 319, 75, MUTED)
    return d


def alarm():
    """From voltage to temperature"""
    d = Drawing(
        397,
        153,
        "A voltage X with Gaussian mean 2 and variance 0.09 enters a calibration stage. It subtracts five times the voltage from 40 and sends temperature Y to the alarm.",
    )
    d.rect(3, 30, 112, 91, PALE, BLUE, radius=4)
    d.label(59, 57, "Voltage X", BLUE, 16, True)
    d.label(59, 92, "N(2, 0.09)", INK, 17)
    d.arrow(116, 75, 145, 75)
    d.rect(147, 30, 105, 91, MINT, TEAL, radius=4)
    d.label(199, 75, "40 − 5 X", TEAL, 18, True)
    d.arrow(254, 75, 286, 75)
    d.rect(288, 30, 106, 91, PEACH, RUST, radius=4)
    d.label(341, 56, "Y", RUST, 19, True)
    d.label(341, 92, "degrees", INK, 16)
    return d


def band():
    """Symmetric Gaussian thresholds"""
    d = Drawing(
        405,
        172,
        "The Gaussian density is centered at 12. Two thresholds at 12 minus a and 12 plus a bound the central region. The shaded tails together contain 12 percent.",
    )
    z = NormalDist().inv_cdf(0.94)

    def point(t):
        return (196 + 47 * t, 125 - 102 * exp(-t * t / 2))

    curve = [point(i / 20) for i in range(-75, 76)]
    for j, part in enumerate(
        [
            [p for p in curve if p[0] < 196 - 47 * z] + [point(-z)],
            [point(z)] + [p for p in curve if p[0] > 196 + 47 * z],
        ]
    ):
        d.area([(part[0][0], 125), *part, (part[-1][0], 125)], PEACH)
        x, y = part[0] if j else part[-1]
        d.line(x, y, x, 125, RUST, 2.2)
    d.line(196, 23, 196, 125, MUTED, 1.2, "4 3")
    d.path(curve, BLUE, 2.4)
    d.axis(14, 125, 379, [(196 - 47 * z, "12 − a"), (196, 12), (196 + 47 * z, "12 + a")], "W", 22)
    for x in (64, 328):
        d.label(x, 60, "Alarm", RUST, 16, True)
        d.arrow(x, 74, 100 if x == 64 else 292, 119, RUST)
    return d


def ribbon():
    """Mean ribbon cut position"""
    d = Drawing(
        378,
        136,
        "A twelve-centimeter ribbon. A mark at six shows the mean cut position. The cutting interval is unknown.",
    )
    d.rect(30, 57, 312, 25, PALE, BLUE)
    for x in (30, 342):
        d.line(x, 83, x, 100, MUTED, 1.2, "3 3")
    d.axis(18, 104, 361, [(30, 0), (186, 6), (342, 12)])
    d.label(186, 17, "Mean cut position", TEAL, bold=True)
    d.arrow(186, 32, 186, 53, TEAL)
    d.line(186, 57, 186, 101, TEAL, 2, "4 4")
    d.label(302, 34, "12 cm", BLUE)
    return d


def shortstrip():
    """Uniform cut along a strip"""
    d = Drawing(
        378,
        138,
        "An eight-centimeter strip. The cut is uniform from one centimeter to five centimeters from the left.",
    )
    d.rect(30, 57, 312, 25, PALE, BLUE)
    d.rect(69, 57, 156, 25, MINT, TEAL)
    d.label(147, 19, "Cutting range", TEAL, bold=True)
    d.path([(69, 52), (69, 37), (225, 37), (225, 52)], TEAL)
    for x in (30, 69, 225, 342):
        d.line(x, 83, x, 101, MUTED, 1.2, "3 3")
    d.axis(18, 104, 361, [(30, 0), (69, 1), (225, 5), (342, 8)])
    d.label(302, 34, "8 cm", BLUE)
    return d


def offset():
    """Gaussian reading between two limits"""
    d = Drawing(
        373, 165, "A Gaussian density peaks at 1. Vertical lines mark −3 and 3 on the reading axis."
    )

    def X(z):
        return 171 + 23 * z

    d.axis(11, 126, 349, [(X(z), str(z).replace("-", "−")) for z in (-3, 0, 1, 3)], "x", 20)
    for z in (-3, 3):
        d.line(X(z), 21, X(z), 126, RUST, 2, "5 5")
    d.path(
        [(X(j / 20), 126 - 104 * exp(-0.5 * ((j / 20 - 1) / 2) ** 2)) for j in range(-129, 150)],
        BLUE,
        3,
    )
    d.line(X(1), 22, X(1), 126, TEAL, 1.6, "4 4")
    d.dot(X(1), 22, 4, BLUE)
    return d
