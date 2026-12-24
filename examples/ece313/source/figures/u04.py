"""Area, inspection data and changes of sampling or decision rules."""

from .drawing import BLUE, GRID, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing, table


def tile():
    """Tile inspection areas"""
    d = Drawing(
        362,
        159,
        "Two identical tiles. The first inspection covers half of a tile and the second covers a whole tile. "
        "Flaws have the same mean rate per unit of area.",
    )
    for j, (x, name) in enumerate([(34, "Half tile"), (208, "Whole tile")]):
        d.rect(x, 8, 120, 120, PAPER)
        d.rect(x, 8, 60 + 60 * j, 120, PALE)
        for i in range(1, 6):
            d.line(x + 20 * i, 8, x + 20 * i, 128, GRID, 1)
            d.line(x, 8 + 20 * i, x + 120, 8 + 20 * i, GRID, 1)
        d.rect(x, 8, 120, 120, "none", MUTED)
        d.rect(x, 8, 60 + 60 * j, 120, "none", BLUE, 2.2)
        d.label(x + 60, 145, name, BLUE, bold=True)
    return d


def replace():
    """Revising a count"""
    return table(
        "Three equal inspections show counts 0, 1 and 8. The new data replace the 8 with 0.",
        [("Tile", "A", "B", "C"), ("Before", 0, 1, 8), ("After", 0, 1, 0)],
        heading=92,
        cell=75,
    )


def signed():
    """Positive and negative errors"""
    d = Drawing(
        350, 105, "The instrument allows negative and positive errors. Its mean is at zero."
    )
    d.axis(12, 70, 335, [(58, "−1"), (170, 0), (282, "+1")])
    d.line(170, 38, 170, 70, BLUE, 2)
    d.label(170, 18, "Mean", BLUE, bold=True)
    d.label(75, 47, "Negative", MUTED)
    d.label(268, 47, "Positive", MUTED)
    return d


def threshold():
    """Changing the stopping rule"""
    d = Drawing(
        382,
        149,
        "The old rule stops for three or more flaws. The new rule stops for two or more. "
        "Count two is the only column where the actions differ.",
    )
    for i, text in enumerate(("0", "1", "2", "3", "4", "5+")):
        d.label(112 + 48 * i, 24, text)
    d.label(44, 24, "Count", MUTED)
    for i, (name, start) in enumerate([("Old", 3), ("New", 2)]):
        y = 43 + i * 48
        d.label(46, y + 18, name, MUTED, bold=True)
        d.rect(88, y, start * 48, 36, MINT, TEAL)
        d.rect(88 + 48 * start, y, (6 - start) * 48, 36, "#f9e1ce", RUST)
        d.label(88 + 24 * start, y + 18, "Run", TEAL, bold=True)
        d.label(88 + 24 * (6 + start), y + 18, "Stop", RUST, bold=True)
    return d


def empty():
    """Zero counts and possible means"""
    d = Drawing(
        358,
        132,
        "Four observations are zero. The allowed Poisson means start just above zero. "
        "The open circle excludes zero.",
    )
    for i in range(4):
        x = 23 + i * 83
        d.rect(x, 9, 62, 41, PALE, BLUE, radius=3)
        d.label(x + 31, 30, "0", BLUE, 18, True)
    d.label(67, 86, "Mean", MUTED)
    d.arrow(115, 86, 342, 86, TEAL, 2.6)
    d.dot(115, 86, 6, PAPER, TEAL, 2.1)
    d.label(115, 113, "0", TEAL)
    return d


def bound():
    """Mean and upper tail"""
    d = Drawing(
        368,
        102,
        "A number line starts at zero. The mean is at three and the proposed tail begins at eight.",
    )
    d.axis(15, 70, 353, [(24 + 30 * i, i if i in (0, 3, 8, 10) else "") for i in range(11)])
    d.line(114, 38, 114, 70, BLUE, 2.3)
    d.label(114, 19, "Mean", BLUE, bold=True)
    d.arrow(264, 55, 353, 55, RUST, 3)
    d.dot(264, 55, 4.5, RUST)
    d.label(301, 23, "Tail", RUST, bold=True)
    return d


def copies():
    """Nine readings or nine copies"""
    d = Drawing(
        355,
        173,
        "In the first average each of nine readings comes from its own measurement. "
        "In the second, all nine copies come from the same measurement.",
    )
    for j, label in enumerate(("Separate measurements", "One measurement")):
        y = 48 + 61 * j
        d.label(176, y + (-33 if not j else 48), label, BLUE if not j else TEAL, bold=True)
        for i in range(9):
            x = 30 + i * 37
            d.rect(x - 16, y - 15, 32, 30, MINT if j else PALE, TEAL if j else BLUE, radius=4)
            d.label(x, y, "X" if j else str(i + 1), TEAL if j else BLUE, 15, True)
            if j:
                d.line(x, y + 15, x, y + 24, TEAL, 1.4)
    d.line(30, 133, 326, 133, TEAL)
    return d


def surveys():
    """Miss limits in two surveys"""
    return table(
        "The first and second surveys use n observations each. "
        "The permitted miss probabilities are 4 and 1 percent respectively.",
        [("Survey", "First", "Second"), ("Sample size", "n", "n"), ("Miss limit", "4%", "1%")],
        heading=137,
        cell=103,
    )


def prior():
    """Relative probabilities before inspection"""
    d = Drawing(
        362,
        121,
        "Before observing the count, the calibrated state has four times the probability of the misaligned state.",
    )
    for j, (name, width) in enumerate([("Calibrated", 180), ("Misaligned", 45)]):
        y = 35 + 54 * j
        d.label(119, y, name, MUTED, 16, False, "end")
        d.rect(138, y - 15, width, 30, BLUE if not j else RUST)
        d.label(138 + width + 21, y, 4 if not j else 1, BLUE if not j else RUST, 17, True)
    return d


def practice():
    """Sample mean of independent readings"""
    d = Drawing(
        372,
        134,
        "Independent readings with common mean m and variance 9 are added, then divided by n.",
    )
    for x, name in [(18, "X₁"), (96, "X₂"), (214, "Xₙ")]:
        d.rect(x, 24, 55, 46, PALE, BLUE, radius=4)
        d.label(x + 27, 47, name, BLUE, 18, True)
    d.label(83, 47, "+")
    d.label(181, 47, "+ … +", size=15)
    d.line(17, 84, 270, 84, BLUE)
    d.label(144, 108, "n", BLUE, 19, True)
    d.arrow(287, 84, 316, 84, TEAL)
    d.label(345, 84, "X", TEAL, 21, True)
    d.line(337, 72, 353, 72, TEAL, 2)
    return d


def logger():
    """Repeated log entries"""
    d = Drawing(
        362,
        176,
        "Twenty independent readings. Each contributes five identical entries. The first, second and last group are shown.",
    )
    d.label(65, 18, "Reading", BLUE, bold=True)
    d.label(239, 18, "Saved entries", TEAL, bold=True)
    for j, (name, y) in enumerate([("X₁", 49), ("X₂", 90), ("X₂₀", 149)]):
        d.label(65, y, name, BLUE, 17, True)
        d.arrow(90, y, 127, y, MUTED)
        for i in range(5):
            d.rect(136 + i * 43, y - 17, 39, 34, MINT, TEAL, radius=4)
            d.label(156 + i * 43, y, name, TEAL, 16)
    for x in [65, 242]:
        d.label(x, 119, "⋮", MUTED, 19)
    return d


def unequal():
    """Unequal numbers of copies"""
    d = Drawing(
        364,
        135,
        "The eight stored values are A, B, C, C, D, D, D, D. Different letters denote independent readings.",
    )
    d.label(182, 17, "Original readings", BLUE, bold=True)
    for i, (letter, x) in enumerate(zip("ABCD", [35, 77, 140, 266])):
        d.label(x, 43, letter, BLUE, 17, True)
    for i, letter in enumerate("ABCCDDDD"):
        x = 35 + 42 * i
        d.line(dict(A=35, B=77, C=140, D=266)[letter], 54, x, 73, MUTED, 1.6)
        d.rect(x - 19, 73, 38, 30, MINT, TEAL, radius=4)
        d.label(x, 88, letter, TEAL, 17, True)
    d.label(182, 119, "Stored entries", TEAL, bold=True)
    return d


def calls():
    """Calls in two time windows"""
    return table(
        "The two-minute window has four calls. The separate three-minute window has no calls.",
        [("Window", "First", "Second"), ("Minutes", 2, 3), ("Calls", 4, 0)],
        heading=105,
        cell=95,
    )


def runs():
    """Attempts until connection"""
    return table(
        "Three tests connect at tries 4, 1 and 2. The fourth test records one failed try before observation ends.",
        [("Run", "1", "2", "3", "4"), ("Tries", 4, 1, 2, 1), ("Last try", "S", "S", "S", "F")],
        heading=88,
        cell=59,
    )
