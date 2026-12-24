"""Elementary outcomes, membership and arrangements."""

from .drawing import BLUE, GRID, INK, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing


def lamps():
    """Outcomes for two lamps"""
    d = Drawing(
        350,
        105,
        "Four equally likely pairs of left and right lamps. A filled dot means lit. "
        "The patterns are 00, 01, 10 and 11.",
    )
    for i, pattern in enumerate(("00", "01", "10", "11")):
        x = 46 + 86 * i
        d.rect(x - 36, 6, 72, 64, PALE, GRID, radius=6)
        for j, lamp in enumerate(pattern):
            u = x - 15 + 30 * j
            d.label(u, 22, "LR"[j], MUTED, 14)
            d.dot(u, 48, 10, RUST if lamp == "1" else PAPER, RUST if lamp == "1" else MUTED)
        d.label(x, 88, pattern, INK, 17, True)
    return d


def alarms():
    """Alarm states"""
    d = Drawing(
        360,
        116,
        "A two by two grid. Rows show alarm A silent or sounding, "
        "columns show alarm B silent or sounding. Each cell describes a possible joint state.",
    )
    d.label(236, 12, "Alarm B", BLUE, bold=True)
    for i, state in enumerate(("Silent", "Sounding")):
        d.label(181 + i * 109, 37, state)
        d.label(113, 65 + i * 32, state, anchor="end")
        for j in range(2):
            d.rect(128 + j * 109, 51 + i * 32, 106, 29, PALE, GRID)
            d.dot(181 + j * 109, 65 + i * 32, 3.5, BLUE)
    d.label(23, 34, "A", TEAL, bold=True)
    d.line(22, 48, 22, 105, TEAL, 2.4)
    return d


def panel():
    """Plug and cap positions"""
    d = Drawing(
        332,
        116,
        "Four numbered sockets. The plug sits in socket 1 and the cap in socket 3. "
        "Sockets 2 and 4 are empty.",
    )
    d.rect(6, 7, 320, 74, PALE, GRID, radius=6)
    for i in range(4):
        x = 46 + 80 * i
        d.label(x, 24, i + 1, MUTED, 15)
        d.dot(x, 54, 17, PAPER, MUTED)
        if i == 0:
            d.rect(x - 12, 42, 24, 24, BLUE, INK, radius=3)
            d.label(x, 101, "Plug", BLUE, bold=True)
        if i == 2:
            d.dot(x, 54, 13, RUST)
            d.label(x, 101, "Cap", RUST, bold=True)
    return d


def columns():
    """Adding a column"""
    d = Drawing(
        380,
        115,
        "Two grids with two rows each. The first has three columns. "
        "The second has the same grid with a fourth column added on the right.",
    )
    for start, n in [(9, 3), (222, 4)]:
        if n == 4:
            d.rect(start + 111, 10, 37, 74, MINT)
        for j in range(n + 1):
            d.line(start + 37 * j, 10, start + 37 * j, 84, BLUE, 2)
        for i in range(3):
            d.line(start, 10 + i * 37, start + 37 * n, 10 + i * 37, BLUE, 2)
        d.label(start + 18.5 * n, 101, f"{n} columns")
    d.arrow(143, 48, 197, 48, TEAL, 2.5, 10)
    return d


def meter():
    """Sensor display states"""
    d = Drawing(
        355,
        126,
        "Two on or off sensors feed one color display. Its gray output means no active sensor. "
        "Green means one or two active sensors.",
    )
    for i, name in enumerate(("Left", "Right")):
        y = 29 + 68 * i
        d.rect(8, y - 19, 84, 38, PALE, BLUE, radius=4)
        d.label(50, y, name, BLUE, bold=True)
        d.path([(93, y), (115, y), (115, 63)], BLUE)
    d.arrow(115, 63, 156, 63, BLUE, 2)
    d.rect(160, 11, 186, 105, PAPER, MUTED, radius=6)
    for i, (color, state) in enumerate([(MUTED, "None"), (TEAL, "One or two")]):
        y = 40 + 46 * i
        d.rect(177, y - 12, 29, 24, color, radius=3)
        d.label(220, y, state, color, 16, True, "start")
    return d


def relay():
    """Warning and trip events"""
    d = Drawing(
        360,
        153,
        "Inside the set of all trials, the trip event with probability 0.2 lies "
        "entirely within the warning event with probability 0.6.",
    )
    d.rect(5, 5, 350, 143, PAPER, GRID, radius=4)
    d.rect(15, 16, 229, 120, PALE, BLUE, 1.8, 8)
    d.label(130, 41, "Warning   0.6", BLUE, bold=True)
    d.rect(34, 63, 102, 55, MINT, TEAL, 1.8, 7)
    d.label(85, 90, "Trip  0.2", TEAL, bold=True)
    d.label(297, 62, "All")
    d.label(297, 84, "trials")
    return d


def probes():
    """Choosing three probes"""
    d = Drawing(
        350,
        115,
        "A sample choice of three probes, B, C and E, from five distinct probes. "
        "The role of reference has yet to be assigned.",
    )
    d.rect(14, 9, 322, 63, PAPER, GRID, radius=5)
    for i, name in enumerate("ABCDE"):
        x = 47 + 64 * i
        selected = name in "BCE"
        d.dot(x, 40, 21, BLUE if selected else PAPER, BLUE if selected else GRID)
        d.label(x, 40, name, PAPER if selected else MUTED, 17, True)
        if selected:
            d.line(x, 66, x, 79, BLUE, 2)
    d.line(111, 79, 303, 79, BLUE, 2)
    d.label(207, 99, "One selected set", BLUE)
    return d


def motors():
    """Displacements of two motors"""
    d = Drawing(
        390,
        144,
        "Motor A moves either two units left or two units right, with probability one half each. "
        "Motor B always remains at the origin.",
    )
    for j, name in enumerate(("Motor A", "Motor B")):
        y = 48 + 56 * j
        d.label(49, y, name, MUTED, bold=True)
        d.line(115, y, 371, y, GRID)
        for x in (132, 243, 354):
            d.line(x, y - 4, x, y + 4, MUTED, 1.5)
    for x in [132, 354]:
        d.arrow(243, 48, x, 48, BLUE, 2.4, 10)
        d.label(x, 21, "1/2", BLUE, bold=True)
    d.dot(243, 104, 6, TEAL)
    d.label(243, 82, "1", TEAL, bold=True)
    for x, t in zip((132, 243, 354), ("−2", 0, "+2")):
        d.label(x, 128, t)
    return d


def practice():
    """Two people choosing seats"""
    d = Drawing(
        360, 137, "Five seats in a row numbered one to five. Ari and Bo have not chosen seats."
    )
    for j, (x, name) in enumerate([(126, "Ari"), (234, "Bo")]):
        d.rect(x - 44, 8, 88, 34, MINT if j else PALE, TEAL if j else BLUE, radius=6)
        d.label(x, 24, name, TEAL if j else BLUE, bold=True)
    for i in range(5):
        x = 42 + 69 * i
        d.rect(x - 25, 58, 50, 50, PAPER, MUTED, 1.5, 6)
        d.rect(x - 23, 98, 46, 12, PALE, BLUE, radius=3)
        d.line(x - 20, 111, x - 20, 125, BLUE, 2)
        d.line(x + 20, 111, x + 20, 125, BLUE, 2)
        d.label(x, 78, i + 1, INK, bold=True)
    return d


def ring():
    """Five seats in a ring"""
    d = Drawing(
        255,
        188,
        "Seats 1 through 5 follow one another clockwise. A dashed connection joins seat 5 back to seat 1.",
    )
    seats = [(128, 26), (201, 81), (173, 159), (82, 159), (54, 81)]
    d.path(seats, BLUE, 2.5)
    d.line(*seats[-1], *seats[0], RUST, 2.5, "5 4")
    for n, (x, y) in enumerate(seats, 1):
        d.dot(x, y, 17, PAPER, BLUE, 2)
        d.label(x, y, n, BLUE, 16, True)
    return d


def eight_seats():
    """Eight seats around a table"""
    from math import cos, pi, sin

    d = Drawing(
        272,
        224,
        "Eight empty seats numbered clockwise from 1 to 8 at equal intervals around a circular table.",
    )
    d.dot(136, 112, 65, PALE, BLUE)
    for i in range(8):
        x, y = 136 + 90 * sin(i * pi / 4), 112 - 90 * cos(i * pi / 4)
        d.dot(x, y, 16, PAPER, BLUE)
        d.label(x, y, i + 1, BLUE, 16, True)
    return d


def _vans(counts, mean):
    d = Drawing(
        392,
        164,
        f"The possible crate counts are {counts[0]}, {counts[1]} and {counts[2]}. The required mean is {mean}.",
    )
    for i, c in enumerate(counts):
        x = 67 + 129 * i
        d.rect(x - 58, 60, 116, 62, PALE, BLUE, radius=4)
        for j in range(c):
            d.rect(x + (j - c / 2) * 25 + 1, 79, 23, 24, PAPER, TEAL, 2, radius=1)
        d.label(x, 140, c, BLUE, 17, True)
    d.label(196, 25, "Mean = " + str(mean), INK, 18, True)
    return d


def crates():
    """Crates in a shipment"""
    return _vans((0, 1, 4), 2)


def van():
    """Crates in a van"""
    return _vans((1, 3, 4), 3)


def slider():
    """Moving probability mass"""
    d = Drawing(
        355, 127, "Stops at −3, 0 and 3. From the center, shift 0.1 of the probability to each end."
    )
    d.axis(14, 92, 332, [(54, "−3"), (178, 0), (302, 3)], "x", 19)
    d.line(178, 78, 178, 51, BLUE, 2)
    for x in (54, 302):
        d.dot(x, 92, 5, TEAL)
        d.line(178, 51, x, 51, BLUE, 2)
        d.arrow(x, 51, x, 80, BLUE, 2)
        d.label(x, 25, "+0.1", TEAL, bold=True)
    d.dot(178, 92, 5, RUST)
    d.label(178, 25, "−0.2", RUST, bold=True)
    return d
