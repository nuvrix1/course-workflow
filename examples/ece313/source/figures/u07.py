"""Overlapping counts, continuity correction, transformations and sums."""

from .drawing import BLUE, GRID, MINT, MUTED, PALE, PAPER, TEAL, Drawing


def _camera():
    d = Drawing(
        383,
        148,
        "Each camera watches two of the three minutes. They share only the interval between minutes 1 and 2.",
    )
    for i, (name, x, y, color) in enumerate(
        [("Camera 1", 99, 23, BLUE), ("Camera 2", 185, 65, TEAL)]
    ):
        d.label(47, y + 3, name, color, 15, True)
        d.rect(x, y - 7, 172, 20, PALE if i == 0 else MINT, color, 1.8, 2)
    for j in (1, 2):
        d.line(99 + 86 * j, 7, 99 + 86 * j, 103, MUTED, 1.5, "4 4")
    d.axis(91, 104, 374, [(99 + 86 * j, j) for j in range(4)])
    d.label(47, 104, "Minutes", MUTED)
    return d


def cars():
    """Camera observation windows"""
    return _camera()


def cells():
    """Unit intervals around integer counts"""
    d = Drawing(
        354,
        116,
        "Three adjacent unit cells centered at 16, 17 and 18. The marked cell is centered at 17.",
    )
    for j in range(3):
        d.rect(28 + 98 * j, 23, 98, 55, MINT if j == 1 else PALE, TEAL if j == 1 else BLUE)
        d.line(77 + 98 * j, 24, 77 + 98 * j, 78, MUTED, 1.3, "4 3")
    d.axis(14, 79, 342, [(77 + 98 * j, j + 16) for j in range(3)])
    return d


def square():
    """Squared output with a cutoff"""
    d = Drawing(
        350,
        124,
        "The input interval extends from 0 to 4. The output rule squares its input. "
        "The output cutoff is 4.",
    )
    d.label(17, 83, "x", BLUE, italic=True)
    d.line(44, 83, 317, 83, BLUE, 4)
    d.axis(39, 84, 344, [(44 + 68.25 * i, i) for i in range(5)])
    d.rect(130, 10, 90, 40, PALE, BLUE, radius=5)
    d.label(175, 30, "x² ≤ 4", BLUE, 18, True)
    return d


def constant():
    """Constant output"""
    d = Drawing(
        338,
        145,
        "The function g(x) is a horizontal line at the same height c across the input axis.",
    )
    d.arrow(44, 123, 44, 13)
    d.label(78, 14, "g(x)", BLUE)
    d.axis(16, 120, 306, [], "x")
    d.label(26, 56, "c", TEAL, 18, True)
    d.line(44, 56, 286, 56, TEAL, 3)
    return d


def shared():
    """Two cameras reporting one car each"""
    d = _camera()
    d.alt += " They report a single car each."
    d.label(304, 26, "1 car", BLUE, 15, True)
    d.label(145, 68, "1 car", TEAL, 15, True)
    return d


def average():
    """Average of a hundred errors"""
    d = Drawing(
        380,
        128,
        "One hundred independent errors feed a sum, which is divided by one hundred to form the average.",
    )
    for i, num in enumerate(("1", "2", "…", "100")):
        y = 17 + 31 * i
        d.label(100, y, "Error " + num if i != 2 else num, MUTED, 16, False, "end")
        if i != 2:
            d.line(110, y, 142, 63, GRID)
    d.rect(143, 41, 66, 44, PALE, BLUE, radius=4)
    d.label(176, 63, "Sum", BLUE, bold=True)
    d.arrow(216, 63, 278, 63)
    d.label(247, 38, "÷ 100", MUTED)
    d.rect(282, 41, 91, 44, MINT, TEAL, radius=4)
    d.label(328, 63, "Average", TEAL, bold=True)
    return d


def fold():
    """Absolute value with an output cutoff"""
    d = Drawing(
        363,
        178,
        "The absolute value graph is drawn for inputs from −3 through 1. "
        "A dashed horizontal line marks the output level 2.",
    )
    d.axis(9, 144, 340, [(44 + 56 * i, str(i - 3).replace("-", "−")) for i in range(6)], "x")
    d.arrow(212, 146, 212, 7)
    d.label(248, 13, "|x|", TEAL, 18, True)
    d.line(20, 64, 338, 64, MUTED, 1.7, "5 5")
    d.label(194, 51, 2, MUTED)
    d.path([(44, 24), (212, 144), (268, 104)], TEAL, 3.2)
    d.line(44, 24, 44, 144, GRID, 1.6, "5 5")
    d.line(268, 104, 268, 144, GRID, 1.6, "5 5")
    d.dot(44, 24, 4, TEAL)
    d.dot(268, 104, 4, TEAL)
    return d


def practice():
    """Square of a uniform input"""
    d = Drawing(
        345, 144, "A uniform input X from −1 to 2 is sent to a meter that reports the square of X."
    )
    d.axis(22, 93, 202, [(32, "−1"), (82, 0), (132, 1), (182, 2)], "X")
    d.rect(32, 47, 150, 45, PALE, BLUE)
    d.label(107, 23, "Uniform", BLUE, bold=True)
    d.arrow(195, 56, 237, 56, TEAL)
    d.rect(242, 25, 90, 61, MINT, TEAL, radius=5)
    d.label(287, 56, "Y = X²", TEAL, 18, True)
    return d


def moved_input():
    """Shifted input to a square-law meter"""
    d = Drawing(
        370,
        128,
        "A uniform input from −3 to 1 feeds the same square-law meter. The event concerns outputs between 1 and 4.",
    )
    d.axis(
        16, 89, 215, [(29 + 42 * j, text) for j, text in enumerate(["−3", "−2", "−1", 0, 1])], "X"
    )
    d.rect(29, 43, 168, 45, PALE, BLUE)
    d.label(114, 21, "Uniform", BLUE, bold=True)
    d.arrow(201, 57, 249, 57, TEAL)
    d.rect(254, 28, 110, 58, MINT, TEAL, radius=5)
    d.label(309, 57, "Y = X²", TEAL, 18, True)
    return d


def overlap():
    """Candidate interval and support"""
    d = Drawing(
        372,
        157,
        "Two number lines share a scale. The candidate interval extends from −1.8 to 1.8. The support extends from −1 to 2.",
    )
    for j, (name, a, b, c) in enumerate([("Candidate", -1.8, 1.8, TEAL), ("Support", -1, 2, BLUE)]):
        y = 42 + 73 * j
        d.label(186, y - 25, name, c, 16, True)
        d.line(11, y, 359, y, GRID)
        left, right = 182 + 76 * a, 182 + 76 * b
        d.line(left, y, right, y, c, 3)
        for x, val in ((left, a), (right, b)):
            d.dot(x, y, 4.5, c)
            d.label(x, y + 20, str(val).replace("-", "−"), c)
        d.line(182, y - 5, 182, y + 5, c)
        d.label(182, y + 20, "0", MUTED)
    return d


def room():
    """Room capacity and overflow"""
    d = Drawing(
        409,
        153,
        "Each of 100 visitors independently joins with probability 0.2. The main room has three rows of nine seats. A second room takes the overflow.",
    )
    d.rect(3, 10, 111, 130, PALE, BLUE, radius=5)
    d.label(58, 49, "100 visitors", BLUE, 15, True)
    d.label(58, 97, "p = 0.2", BLUE, 16)
    d.arrow(117, 72, 141, 72)
    for i in range(27):
        r, c = divmod(i, 9)
        d.rect(146 + c * 17, 41 + r * 22, 13, 17, MINT, TEAL, radius=2)
    d.label(220, 122, "Main room", TEAL, 15, True)
    d.arrow(303, 72, 325, 72)
    d.rect(328, 37, 78, 72, PALE, BLUE, radius=4)
    d.label(367, 72, "Extra", BLUE, 16, True)
    return d


def totals():
    """Sum of timing errors"""
    d = Drawing(
        398,
        151,
        "Forty-eight independent uniform errors from minus one to one second contribute to a sum. The limits are minus seven and plus seven seconds.",
    )
    d.axis(9, 99, 371, [(51, "−7"), (186, 0), (321, 7)], "s", 20)
    d.rect(27, 8, 105, 45, MINT, TEAL, radius=4)
    d.label(79, 30, "U[−1, 1]", TEAL, 17)
    d.label(197, 30, "+   · · ·   +", BLUE, 18)
    d.rect(267, 8, 105, 45, MINT, TEAL, radius=4)
    d.label(319, 30, "U[−1, 1]", TEAL, 17)
    d.label(195, 70, "48 errors", BLUE, 15, True)
    return d


def _calls(stop, first):
    d = Drawing(
        379,
        148,
        f"The first counter reports {first} from minute 0 to minute 2. The second reports one call from minute 1 to minute {stop}.",
    )

    def pos(t):
        return 33 + t * 312 / stop

    for lo, hi, label, y, edge, fill in [
        (0, 2, first, 25, BLUE, PALE),
        (1, stop, "1 call", 73, TEAL, MINT),
    ]:
        d.rect(pos(lo), y - 16, pos(hi) - pos(lo), 32, fill, edge, radius=3)
        d.label(pos((lo + hi) / 2), y, label, edge, bold=True)
        for x in (lo, hi):
            d.dot(pos(x), y, 4, PAPER if x == lo else edge, edge)
    d.line(pos(0), 41, pos(0), 110, MUTED, 1.5, "3 5")
    d.line(pos(stop), 89, pos(stop), 110, MUTED, 1.5, "3 5")
    for x in (1, 2):
        d.line(pos(x), 89, pos(x), 110, MUTED, 1.5, "3 5")
    d.axis(16, 113, 366, [(pos(t), t) for t in range(stop + 1)])
    d.label(72, 71, "Minutes", MUTED, 15)
    return d


def calls():
    """Counts in overlapping time windows"""
    return _calls(3, "2 calls")


def widecalls():
    """Unequal observation windows"""
    return _calls(4, "1 call")


def reading():
    """A single Gaussian observation"""
    d = Drawing(
        363,
        120,
        "One observation at minus two on a reading axis from minus four to four. The model is Gaussian.",
    )
    d.axis(12, 84, 338, [(174 + t * 37, t if t % 2 == 0 else "") for t in range(-4, 5)], "x")
    d.label(100, 18, "Observation", BLUE, bold=True)
    d.arrow(100, 36, 100, 73, BLUE)
    d.dot(100, 84, 5, BLUE)
    return d


def floor():
    """Minimum variance of a meter"""
    d = Drawing(
        379,
        132,
        "A Gaussian meter has known mean four. The reading is four and a half. The variance must be at least one.",
    )
    d.axis(15, 93, 355, [(31 + 53 * k, 3 + k / 2) for k in range(7)], "x")
    d.label(134, 20, "Mean", TEAL, bold=True)
    d.label(236, 20, "Reading", BLUE, bold=True)
    for x, accent in ((137, TEAL), (190, BLUE)):
        d.line(x, 52, x, 93, accent, 2, "4 4")
        d.dot(x, 93, 4, accent)
    d.arrow(134, 34, 137, 51, TEAL)
    d.arrow(227, 34, 190, 51, BLUE)
    return d


def openlimit():
    """Allowed interval of variances"""
    d = Drawing(
        349, 122, "Allowed variances extend from an open endpoint at 1 to a closed endpoint at 4."
    )
    d.label(170, 19, "Allowed variance", BLUE, bold=True)
    d.axis(13, 87, 325, [(27 + j * 66, j) for j in range(5)], "v")
    d.line(93, 56, 291, 56, BLUE, 3)
    for j in (1, 4):
        x = 27 + j * 66
        d.line(x, 61, x, 85, MUTED, 1.5, "4 4")
        d.dot(x, 56, 6, PAPER if j == 1 else BLUE, BLUE, 2)
    return d
