"""From individual outcomes to the distribution of a score."""

from .drawing import BLUE, INK, MUTED, PALE, PAPER, RUST, TEAL, Drawing, table


def spinner():
    """Outcomes of two spins"""
    d = Drawing(
        290,
        192,
        "Rows are first readings 1 through 3. Columns are second readings 1 through 3. "
        "One dot stands for each equally likely ordered pair.",
    )
    d.label(187, 14, "Second spin", BLUE, bold=True)
    d.label(43, 97, "First", TEAL, bold=True)
    d.label(43, 118, "spin", TEAL, bold=True)
    for i in range(3):
        d.label(129 + i * 58, 44, i + 1)
        d.label(80, 75 + i * 44, i + 1)
        for j in range(3):
            d.rect(102 + i * 58, 55 + j * 44, 54, 40, PALE)
            d.dot(129 + i * 58, 75 + j * 44, 4.5, BLUE)
    return d


def shift():
    """Shifting a distribution"""
    d = Drawing(
        378,
        161,
        "The nine equally weighted scores are −2, two copies of −1, "
        "three of 0, two of 1 and one of 2. An arrow moves each stack one step right.",
    )
    d.axis(14, 125, 367, [(42 + 58 * i, str(i - 2).replace("-", "−")) for i in range(6)])
    for i, n in enumerate((1, 2, 3, 2, 1)):
        x = 42 + i * 58
        for j in range(n):
            d.dot(x, 107 - 22 * j, 9, BLUE)
        d.arrow(x, 46, x + 54, 46, RUST, 2, 9)
    d.label(186, 20, "Each score + 1", RUST, 17, True)
    return d


def absolute():
    """Distance from zero"""
    d = Drawing(
        340,
        114,
        "The five possible scores lie at the integers from −2 to 2 on a number line. "
        "Distance is measured from zero.",
    )
    d.axis(10, 78, 330, [(32 + 68 * i, t) for i, t in enumerate(["−2", "−1", 0, 1, 2])])
    for i in range(5):
        d.dot(32 + 68 * i, 78, 5, BLUE)
    d.label(170, 16, "Distance from zero", TEAL, bold=True)
    d.arrow(168, 49, 37, 49, TEAL, 2)
    d.arrow(168, 49, 301, 49, TEAL, 2)
    d.line(168, 40, 168, 68, MUTED, 1.4)
    return d


def reflect():
    """Reflected scores"""
    d = Drawing(
        364,
        145,
        "A positive score at x and the corresponding negative score at −x sit "
        "on opposite sides of zero. A dotted guide shows their positions after reflection.",
    )
    for i, name in enumerate(("X", "−X")):
        y = 35 + 73 * i
        d.label(21, y, name, INK, 16, True)
        d.axis(49, y, 348, [(195, 0)])
        d.dot(288 - 186 * i, y, 6, BLUE if not i else RUST)
        d.label(
            288 - 186 * i,
            y - 19 if not i else y + 20,
            "x" if not i else "−x",
            BLUE if not i else RUST,
            17,
            True,
        )
    d.line(283, 39, 108, 104, MUTED, 1.6, "4 5")
    return d


def missing():
    """Missing probability"""
    return table(
        "Values −2, 0 and 3 have masses 0.35, 0.45 and an unknown mass, respectively.",
        [("Reading", "−2", 0, 3), ("Mass", "0.35", "0.45", "?")],
        head=False,
    )


def clip():
    """Clipped display readings"""
    return table(
        "Inputs −3, −1, 0 and 2 have probabilities 0.1, 0.2, 0.3 and 0.4. "
        "The last row is for the display after clipping.",
        [
            ("Input", "−3", "−1", "0", "2"),
            ("Mass", "0.1", "0.2", "0.3", "0.4"),
            ("Display", "?", "?", "?", "?"),
        ],
        cell=56,
        head=False,
    )


def scale():
    """Scaling and shifting a signal"""
    d = Drawing(
        378, 124, "The new display applies two operations in order. Multiply X by −3. Then add 8."
    )
    d.label(23, 62, "X", INK, 20, True)
    d.arrow(41, 62, 77, 62, INK)
    d.rect(80, 36, 79, 52, PALE, BLUE, radius=5)
    d.label(119, 62, "× (−3)", BLUE, bold=True)
    d.arrow(161, 62, 195, 62)
    d.rect(198, 36, 57, 52, PALE, BLUE, radius=5)
    d.label(226, 62, "+ 8", BLUE, bold=True)
    d.arrow(257, 62, 284, 62)
    d.label(331, 62, "8 − 3X", TEAL, 18, True)
    d.label(119, 15, "Scale", MUTED)
    d.label(225, 15, "Shift", MUTED)
    d.label(105, 108, "Input mean 3", MUTED)
    d.label(260, 108, "Input SD 2", MUTED)
    return d


def token():
    """Token gains and losses"""
    return table(
        "Outcomes 1, 2 and 3 each lose d tokens. Outcome 4 wins six tokens.",
        [("Roll", 1, 2, 3, 4), ("Gain", "−d", "−d", "−d", "+6")],
        heading=78,
        cell=60,
    )


def practice():
    """Amplitude distribution"""
    return table(
        "The three amplitudes are −2, 0 and 1, with masses one quarter, one quarter and one half.",
        [["Amplitude", "−2", "0", "1"], ["Mass", "1/4", "1/4", "1/2"]],
        116,
        72,
    )


def positive():
    """Positive part of a signal"""
    d = Drawing(
        350,
        143,
        "Inputs −2, 0 and 1 have probabilities one quarter, one quarter and one half. "
        "The circuit passes positive inputs and otherwise outputs zero.",
    )
    for i, (x, w) in enumerate([("−2", "¼"), ("0", "¼"), ("1", "½")]):
        y = 27 + 45 * i
        d.rect(5, y - 18, 80, 36, PALE, BLUE, radius=5)
        d.label(45, y, x, BLUE, 18, True)
        d.label(104, y, w, INK, 20)
        d.arrow(125, y, 173, 72 + (i - 1) * 14, MUTED)
    d.rect(180, 37, 117, 70, PAPER, TEAL, radius=5)
    d.label(238, 72, "max(X, 0)", TEAL, 18, True)
    d.arrow(297, 72, 327, 72, TEAL)
    d.label(340, 72, "Y", TEAL, 18, True)
    return d


def trigger():
    """Negative input trigger"""
    return table(
        "Inputs −2, 0 and 1 have probabilities one quarter, one quarter and one half. "
        "The second circuit maps −2 to 2 and the other inputs to 0.",
        [["Input", "−2", "0", "1"], ["Mass", "1/4", "1/4", "1/2"], ["Output", "2", "0", "0"]],
        87,
        77,
    )


def bus():
    """Route pairs and schedule deviations"""
    return table(
        "Check marks group the routes into three pairs, A or B, B or C and A or C. "
        "Deviations from schedule are minus two minutes for A and B, zero for C and m for D.",
        [
            ("Route", "A", "B", "C", "D"),
            ("Minutes", "−2", "−2", "0", "m"),
            ("A or B", "✓", "✓", "", ""),
            ("B or C", "", "✓", "✓", ""),
            ("A or C", "✓", "", "✓", ""),
        ],
        107,
        63,
        31,
    )


def warehouse():
    """Warehouse bay reports"""
    return table(
        "Reports for four warehouse bays give 90 percent for A or B, 60 percent for B or C and 70 percent for A or C.",
        [("Bays", "A or B", "B or C", "A or C"), ("Share", "0.90", "0.60", "0.70")],
        85,
        91,
    )
