"""Givens before conditioning, events and waiting times."""

from .drawing import BLUE, GRID, MUTED, PALE, PAPER, RUST, TEAL, Drawing, table


def _packets(bits):
    nums = [format(i, f"0{bits}b") for i in range(2**bits)]
    rows = len(nums) // 4
    d = Drawing(
        344,
        12 + rows * 36,
        f"All {len(nums)} strings of {bits} bits in binary order. No strings have been excluded.",
    )
    for i, val in enumerate(nums):
        x = 8 + i % 4 * 83
        y = 7 + i // 4 * 36
        d.rect(x, y, 79, 32, PALE, radius=4)
        d.label(x + 39.5, y + 16, val, BLUE, 17, True)
    return d


def packets():
    """Three-bit messages"""
    return _packets(3)


def dice():
    """Outcomes of two rolls"""
    d = Drawing(
        322,
        220,
        "Rows and columns are numbered from 1 through 4. "
        "Rows 2 and 4 of the first roll are outlined. Each cell is a possible pair before the report.",
    )
    d.label(197, 14, "Second roll", BLUE, bold=True)
    d.label(38, 117, "First", MUTED, bold=True)
    d.label(38, 137, "roll", MUTED, bold=True)
    for i in range(4):
        d.label(120 + i * 51, 42, i + 1)
        d.label(77, 75 + i * 39, i + 1, TEAL if i % 2 else MUTED, bold=bool(i % 2))
        for j in range(4):
            d.rect(96 + j * 51, 58 + i * 39, 48, 34, PALE if i % 2 else PAPER, GRID)
        if i % 2:
            d.rect(95, 57 + i * 39, 203, 36, "none", TEAL, 2.4)
    return d


def pairs():
    """Joint and marginal probabilities"""
    return table(
        "For each pair AB, AC and BC the measured joint probability is 1/4 and "
        "the product of the two marginal probabilities is 1/4.",
        [
            ("Pair", "A, B", "A, C", "B, C"),
            ("Joint", "1/4", "1/4", "1/4"),
            ("Product", "1/4", "1/4", "1/4"),
        ],
        heading=105,
        cell=74,
    )


def four():
    """Four packet positions"""
    d = Drawing(
        332,
        96,
        "Four packet positions in order. Each position has the same loss probability. "
        "Three losses and one delivery occurred, but the delivered position is unknown.",
    )
    for i in range(4):
        x = 11 + 80 * i
        d.label(x + 35, 19, f"{i + 1}", MUTED)
        d.rect(x, 36, 70, 50, PALE, BLUE, radius=5)
        d.label(x + 35, 61, "?", BLUE, 20, True)
    return d


def monitor():
    """Four-bit messages"""
    return _packets(4)


def routes():
    """Warning probabilities by route"""
    d = Drawing(
        388,
        184,
        "One half of packets take each route. On the tunnel route the warning probability is 1/2. "
        "On the hill route it is 1/4. The second split also includes packets without a warning.",
    )
    d.label(47, 90, "Packets", BLUE, bold=True)
    for j, route in enumerate(("Tunnel", "Hill")):
        y = 45 + j * 94
        d.line(91, 92, 148, y, BLUE, 2)
        d.label(108, 52 + j * 80, "1/2", BLUE, bold=True)
        d.label(192, y, route, BLUE, bold=True)
        for k, outcome in enumerate(("Warn", "Clear")):
            y2 = y - 23 + 46 * k
            color = RUST if k == 0 else MUTED
            d.line(231, y, 274, y2, color, 2)
            d.label(284, y2, outcome, color, 16, False, "start")
            d.label(359, y2, [["1/2", "1/2"], ["1/4", "3/4"]][j][k], color, 16, True)
    return d


def switches():
    """Joint switch probabilities"""
    return table(
        "Pair closure probabilities are 3/8 for AB, 1/4 for AC and 1/4 for BC. "
        "The probability that all three close is 1/8.",
        [("Closed", "AB", "AC", "BC", "ABC"), ("Joint", "3/8", "1/4", "1/4", "1/8")],
        cell=64,
    )


def stop():
    """Four attempts"""
    d = Drawing(
        350,
        127,
        "An attempt sequence numbered 1 to 4. No outcomes are filled in. The strip contains two successes and two failures.",
    )
    d.arrow(12, 47, 332, 47, MUTED)
    for i in range(4):
        x = 40 + 82 * i
        d.dot(x, 47, 20, PALE, BLUE)
        d.label(x, 47, i + 1, BLUE, 17, True)
    d.path([(21, 77), (21, 83), (306, 83), (306, 77)], MUTED)
    d.label(164, 105, "Two successes in four tries", MUTED)
    return d


def practice():
    """Check bits by shape and color"""
    from .drawing import table

    return table(
        "Each cell gives the check bit for one equally likely message. "
        "Red has bits 0, 1, 0 for circle, square and triangle. Blue has 1, 0, 1.",
        [["Bit", "Circle", "Square", "Triangle"], ["Red", 0, 1, 0], ["Blue", 1, 0, 1]],
        75,
        86,
    )


def variants():
    """Check bit alternatives"""
    return table(
        "There are two messages for every color and shape pair, one with check bit zero and one with bit one.",
        [
            ["Bit", "Circle", "Square", "Triangle"],
            ["Red", "0, 1", "0, 1", "0, 1"],
            ["Blue", "0, 1", "0, 1", "0, 1"],
        ],
        75,
        86,
    )


def team():
    """Runner probabilities"""
    return table(
        "Each of four runners independently meets the pace with probability 3/4. At least two reserves are needed.",
        [("Runner", "A", "B", "C", "D"), ("Probability", "3/4", "3/4", "3/4", "3/4")],
        125,
        60,
    )


def signal():
    """Six scheduled readings"""
    d = Drawing(
        383, 106, "Six scheduled readings in order. Each independently passes with probability 0.4."
    )
    for i in range(6):
        x = 33 + 63 * i
        d.rect(x - 25, 13, 50, 39, PALE, BLUE, radius=4)
        d.label(x, 32, i + 1, BLUE, 16, True)
    d.label(191, 80, "Pass probability   0.4", TEAL, 16, True)
    return d


def restart():
    """Recent attempts"""
    d = Drawing(
        389,
        97,
        "In order, the first five attempts were failure, failure, success, failure and failure. The record ends here.",
    )
    for j in range(5):
        x = 34 + 64 * j
        good = j == 2
        d.label(x, 20, j + 1, MUTED)
        d.rect(x - 29, 42, 58, 40, PALE if good else PAPER, BLUE if good else GRID, radius=3)
        d.label(x, 62, "Sent" if good else "Fail", BLUE if good else MUTED, bold=good)
    d.line(331, 9, 331, 89, MUTED, 1.5, "4 4")
    d.label(360, 62, "?", TEAL, 21, True)
    return d
