"""Decision regions, deadline probabilities and CDF endpoints."""

from .drawing import BLUE, GRID, MINT, MUTED, PALE, PAPER, PEACH, RUST, TEAL, Drawing, table


def flags():
    """Flag rates by source"""
    return table(
        "Old and new each supply half the traffic. Given old, the flag rate is one quarter. "
        "Given new, the rate is three quarters.",
        [("Source", "Old", "New"), ("Traffic", "1/2", "1/2"), ("Flag rate", "1/4", "3/4")],
        heading=123,
        cell=94,
    )


def failure():
    """Four observed failures"""
    d = Drawing(
        361,
        135,
        "Under each transmitter model the first three trials are failures. "
        "A fourth failure is added to the observation. Success probabilities are 1/8 for old and 1/2 for new.",
    )
    for i, name in enumerate(("Old", "New")):
        y = 54 + 50 * i
        d.label(12, y, name, MUTED, 16, True, "start")
        d.label(119, y, ["1/8", "1/2"][i], BLUE, bold=True)
        for j in range(4):
            x = 188 + j * 42
            d.rect(
                x - 18,
                y - 18,
                36,
                36,
                PEACH if j == 3 else PALE,
                RUST if j == 3 else GRID,
                radius=3,
            )
            d.label(x, y, "F", RUST if j == 3 else BLUE, bold=True)
    d.label(119, 14, "P(success)", MUTED, 15)
    d.label(230, 14, "First three", MUTED, 15)
    d.label(316, 14, "Next", RUST, 15)
    return d


def groups():
    """Packet arrival patterns"""
    d = Drawing(
        365,
        142,
        "Half the packets arrive uniformly from 0 to 2 seconds. A single group "
        "containing the other half arrives at 4 seconds.",
    )
    d.axis(16, 105, 340, [(27 + i * 72, i) for i in range(5)], "s")
    d.path([(27, 93), (27, 70), (171, 70), (171, 93)], BLUE, 2.4)
    for j in range(12):
        d.line(33 + 12 * j, 79, 33 + 12 * j, 95, BLUE, 2)
    d.dot(315, 105, 6, RUST)
    d.line(315, 57, 315, 99, RUST, 2.5)
    d.label(99, 50, "Uniform", BLUE)
    d.label(99, 25, "1/2", BLUE, bold=True)
    d.label(315, 35, "1/2", RUST, bold=True)
    return d


def continuous():
    """Continuous cumulative distribution"""
    d = Drawing(
        320,
        169,
        "Near seven the CDF rises smoothly to a filled point and keeps rising. "
        "The graph shows a neighborhood of seven.",
    )
    d.arrow(28, 142, 28, 9)
    d.label(47, 12, "F", bold=True)
    d.axis(15, 139, 284, [(154, 7)], "t")
    d.line(154, 139, 154, 76, MUTED, 1.4, "5 5")
    d.path(
        [(x, 76 - 0.46 * (x - 154) + 0.000008 * (x - 154) ** 3) for x in range(54, 265)], BLUE, 3
    )
    d.dot(154, 76, 5, BLUE)
    return d


def mix():
    """Relative traffic and marker rates"""
    return table(
        "Old to new traffic weights are two to one. Old to new marker rates are in the ratio one to four. "
        "The readings describe relative rates on each row.",
        [("Source", "Old", "New"), ("Traffic ratio", "2", "1"), ("Rate ratio", "1", "4")],
        heading=150,
        cell=97,
    )


def acceptance():
    """Decisions at different waiting times"""
    d = Drawing(
        366,
        145,
        "The old rule predicts new for waits 1 through 3. The tighter rule predicts new only for wait 1. "
        "The other waits produce a prediction of old.",
    )
    d.label(55, 18, "Wait", MUTED)
    for j, val in enumerate(["1", "2", "3", "4+"]):
        d.label(125 + j * 59, 18, val, MUTED)
    for i, name in enumerate(("Original", "Tighter")):
        y = 39 + i * 50
        d.label(48, y + 18, name, MUTED, 16, True)
        for j in range(4):
            ok = j < (3 if i == 0 else 1)
            d.rect(97 + 59 * j, y, 55, 36, MINT if ok else PALE)
            d.label(124 + 59 * j, y + 18, "New" if ok else "Old", TEAL if ok else BLUE, bold=True)
    return d


def jump():
    """Cumulative distribution near a deadline"""
    d = Drawing(
        340,
        177,
        "Near deadline d the CDF approaches the open point at 0.6 from the left. "
        "The filled point at d is at 0.9 and the curve continues to the right.",
    )
    d.axis(48, 142, 303, [(179, "d")], "t")
    d.arrow(56, 147, 56, 7)
    d.label(81, 14, "F", bold=True)
    for value, y in [("0.6", 80), ("0.9", 36)]:
        d.label(27, y, value, RUST, bold=True)
        d.line(56, y, 179, y, GRID, 1.5, "4 4")
    d.line(179, 142, 179, 36, MUTED, 1.5, "4 4")
    d.path([(82, 109), (179, 80)], BLUE, 3)
    d.path([(179, 36), (282, 27)], BLUE, 3)
    d.dot(179, 80, 5.5, PAPER, BLUE, 2.6)
    d.dot(179, 36, 5.5, BLUE)
    return d


def practice():
    """Prior probabilities and click rates"""
    return table(
        "Before listening, H1 has prior 0.1 and H0 has prior 0.9. "
        "A click occurs with probability 0.8 under H1 and 0.2 under H0.",
        [["State", "H₀", "H₁"], ["Prior", "0.9", "0.1"], ["Click rate", "0.2", "0.8"]],
        112,
        95,
    )


def _location(p):
    return table(
        f"The new prior of H1 is {p} and that of H0 is {1 - p:.1f}. "
        "The click rate is 0.8 under H1 and 0.2 under H0.",
        [["State", "H₀", "H₁"], ["Prior", f"{1 - p:.1f}", str(p)], ["Click rate", "0.2", "0.8"]],
        112,
        95,
    )


def second_location():
    """Prior probabilities at the second location"""
    return _location(0.3)


def third_location():
    """Prior probabilities at the third location"""
    return _location(0.4)


def clicks():
    """Trials by state"""
    d = Drawing(
        341,
        155,
        "A hundred trials include ten trials in state one. The first row of ten dots represents state one. Each remaining row represents ten trials in state zero.",
    )
    for j in range(10):
        for i in range(10):
            d.dot(24 + 15 * i, 15 + 13.6 * j, 4.3, TEAL if j == 0 else BLUE)
    for y, z, col in [(15, "State 1", TEAL), (81, "State 0", BLUE)]:
        d.line(180, y, 204, y, col, 1.7)
        d.label(217, y, z, col, 16, True, "start")
    d.path([(173, 24), (180, 24), (180, 144), (173, 144)], BLUE, 1.7)
    return d


def heavy_prior():
    """Higher prior probability of state one"""
    return table(
        "H1 has prior 0.85 and H0 has prior 0.15. The conditional click rates are 0.8 for H1 and 0.2 for H0.",
        [["State", "H₀", "H₁"], ["Prior", "0.15", "0.85"], ["Click rate", "0.2", "0.8"]],
        112,
        95,
    )


def _cumulative(x_a, x_b, heights, alt, axis):
    d = Drawing(455, 260, alt)
    x, y, z, w = heights

    def top(f):
        return 222 - 184 * f

    d.arrow(61, 222, 61, 16)
    d.arrow(61, 222, 440, 222)
    d.label(25, 19, "F", BLUE, 17, True)
    d.label(420, 245, axis, MUTED, 15)
    for value in [*heights, 1]:
        pos = top(value)
        d.label(49, pos, f"{value:g}", MUTED, 15, anchor="end")
        d.line(61, pos, 137 if value <= y else 336 if value <= w else 391, pos, GRID, 1.3, "5 4")
    for pos, name, lo, hi in ((137, x_a, x, y), (336, x_b, z, w)):
        d.line(pos, top(lo), pos, 222, GRID, 1.5, "4 3")
        d.label(pos, 241, name, BLUE, 16, True)
    d.line(61, 222, 137, top(x), BLUE, 3)
    d.line(137, top(y), 336, top(z), BLUE, 3)
    d.line(336, top(w), 391, top(1), BLUE, 3)
    d.line(391, top(1), 439, top(1), BLUE, 3)
    for pos, lo, hi in ((137, x, y), (336, z, w)):
        d.dot(pos, top(lo), 4.4, PAPER, BLUE, 2.2)
        d.dot(pos, top(hi), 4.6, BLUE)
    return d


def fees():
    """Cumulative distribution of fees"""
    return _cumulative(
        "1",
        "4",
        (0.1, 0.35, 0.7, 0.9),
        "At one dollar the CDF jumps from 0.1 to 0.35. It rises in a straight line to 0.7 at four dollars and jumps to 0.9 there. The two upper points are filled.",
        "Fee",
    )


def billing():
    """Cumulative distribution of billing errors"""
    return _cumulative(
        "−2",
        "2",
        (0.1, 0.25, 0.6, 0.8),
        "The error CDF jumps from 0.1 to 0.25 at −2 and from 0.6 to 0.8 at 2. At both jumps the upper point is filled.",
        "Error",
    )


def traffic():
    """Traffic shares and error rates"""
    return table(
        "Old packets comprise 90% of the traffic and 10% of old packets are misclassified. "
        "New packets comprise 10% of the traffic and 40% of new packets are misclassified.",
        [
            ("Actual source", "Old", "New"),
            ("Traffic share", "90%", "10%"),
            ("Error within source", "10%", "40%"),
        ],
        heading=195,
        cell=86,
    )
