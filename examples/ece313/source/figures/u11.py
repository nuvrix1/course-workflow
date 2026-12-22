"""Confidence widths, Gaussian slices and limiting tolerances."""

from math import cos, exp, pi, sin, sqrt

from .drawing import BLUE, GRID, MINT, MUTED, PALE, PAPER, RUST, TEAL, Drawing


def width():
    """Two confidence interval widths"""
    d = Drawing(
        358,
        136,
        "The two confidence intervals share a center. The first reaches distance h on each side, "
        "the second reaches 2h. The confidence multiplier is fixed.",
    )
    d.line(177, 8, 177, 122, GRID, 1.7, "4 4")
    for i, (y, w, color) in enumerate([(36, 72, BLUE), (104, 144, TEAL)]):
        d.line(177 - w, y, 177 + w, y, color, 3)
        for x in (177 - w, 177 + w):
            d.line(x, y - 9, x, y + 9, color, 2)
        d.dot(177, y, 5, color)
        d.label(177 + w / 2, y - 20, "2h" if i else "h", color, 18, True)
    d.label(125, 70, "Center", MUTED)
    return d


def switch():
    """Random sign switch"""
    d = Drawing(
        360,
        133,
        "An independent switch copies X to Y with probability 2/3, or sets Y to −X with probability 1/3.",
    )
    d.label(31, 66, "X", BLUE, 20, True)
    for j, (y, col, t) in enumerate([(30, BLUE, "X"), (102, RUST, "−X")]):
        d.arrow(61, 66, 159, y, col, 2)
        d.label(96, y, "1/3" if j else "2/3", col, bold=True)
        d.rect(166, y - 22, 161, 44, MINT if not j else PALE, col, radius=3)
        d.label(246, y, "Y = " + t, col, 18, True)
    return d


def _ellipse(d, ox, oy, step, rho, color, scale=2):
    # A level curve of a standardized bivariate normal. No fitted line.
    vals = []
    for i in range(181):
        t = i * pi / 90
        x = cos(t)
        y = rho * x + sqrt(1 - rho**2) * sin(t)
        vals.append((ox + x * scale * step, oy - y * scale * step))
    d.path(vals, color, 2.1)


def regression():
    """Gaussian contour at a fixed observation"""
    d = Drawing(
        321,
        217,
        "A downward tilted Gaussian contour for correlation −0.6. "
        "A vertical guide marks the observed standardized X value 2.",
    )
    d.axis(20, 106, 292, [(134, ""), (206, "")], "X")
    d.arrow(134, 201, 134, 10)
    d.label(119, 119, 0)
    d.label(151, 14, "Y", italic=True)
    _ellipse(d, 134, 106, 36, -0.6, BLUE, 2.4)
    d.line(206, 23, 206, 195, RUST, 1.9, "4 4")
    d.label(254, 36, "X = 2", RUST, bold=True)
    return d


def cube():
    """Symmetric Gaussian inputs"""
    d = Drawing(
        344,
        171,
        "A bell curve symmetric about zero. A negative and a positive input at equal distances "
        "from the center are marked for comparison.",
    )
    d.axis(12, 136, 327, [(115, "−w"), (171, 0), (227, "w")])
    d.path([(171 + z, 136 - 113 * exp(-0.5 * (z / 44) ** 2)) for z in range(-149, 150)], BLUE, 2.7)
    d.line(171, 23, 171, 136, GRID, 1.7, "5 5")
    y = 136 - 113 * exp(-0.5 * (56 / 44) ** 2)
    for x in (115, 227):
        d.line(x, y, x, 136, MUTED, 1.6, "4 4")
        d.dot(x, y, 5, TEAL)
    return d


def teams():
    """Intervals from two samples"""
    d = Drawing(
        370,
        138,
        "Intervals from two independent samples. The centers differ. A dashed vertical guide marks "
        "the same fixed population parameter for both teams.",
    )
    d.line(240, 34, 240, 130, RUST, 1.7, "5 5")
    d.label(240, 15, "Parameter", RUST, bold=True)
    for j, (x, c, t) in enumerate([(187, BLUE, "Team A"), (264, TEAL, "Team B")]):
        y = 58 + 50 * j
        d.label(49, y, t, c, bold=True)
        d.line(x - 79, y, x + 79, y, c, 2.8)
        for a in (x - 79, x + 79):
            d.line(a, y - 9, a, y + 9, c, 2)
        d.dot(x, y, 5, c)
    return d


def channels():
    """Sum and difference channels"""
    d = Drawing(
        348,
        158,
        "Both U and V feed both channels. Channel A adds them. Channel B subtracts V from U.",
    )
    for y, t in [(34, "U"), (124, "V")]:
        d.dot(36, y, 22, PALE, BLUE)
        d.label(36, y, t, BLUE, 18, True)
        d.arrow(59, y, 187, y, BLUE)
        d.arrow(58, y + (7 if y < 80 else -7), 186, 124 if y < 80 else 34, TEAL)
    for y, t in [(34, "A = U + V"), (124, "B = U − V")]:
        d.rect(190, y - 24, 144, 48, MINT, TEAL, radius=4)
        d.label(262, y, t, TEAL, 17, True)
    return d


def tilts():
    """Gaussian contours of opposite tilt"""
    d = Drawing(
        384,
        195,
        "Two standardized Gaussian contours with correlations +0.8 and −0.8. "
        "A vertical guide at the observed first coordinate 1 cuts each contour.",
    )
    for i, rho in enumerate((0.8, -0.8)):
        x = 94 + i * 194
        d.arrow(x - 78, 86, x + 78, 86, GRID)
        d.arrow(x, 160, x, 7, GRID)
        _ellipse(d, x, 86, 32, rho, BLUE if not i else TEAL)
        d.line(x + 32, 13, x + 32, 158, RUST, 1.7, "4 4")
        d.label(x + 61, 10, "1", RUST, bold=True)
        d.label(x, 179, "ρ = " + ("−0.8" if i else "+0.8"), BLUE if not i else TEAL, 17, True)
    return d


def tolerance():
    """Error limits at two sample sizes"""
    d = Drawing(
        367,
        150,
        "Error limits are centered on the true mean. When the number of readings increases from n "
        "to 4n, the interval of tolerated errors shrinks to half its original width.",
    )
    d.line(207, 8, 207, 129, MUTED, 1.6, "4 5")
    for j, w in enumerate((129, 64.5)):
        y = 41 + 68 * j
        d.label(35, y, "4n" if j else "n", MUTED, 18, True)
        d.line(207 - w, y, 207 + w, y, TEAL if j else BLUE, 3.7)
        for x in (207 - w, 207 + w):
            d.line(x, y - 9, x, y + 9, TEAL if j else BLUE, 2.2)
        d.label(263, y - 23, "σ / √(4n)" if j else "σ / √n", TEAL if j else BLUE)
    d.label(206, 139, "μ", MUTED, 18)
    return d


def practice():
    """Covariance matrix for two variables"""
    from .drawing import table

    return table(
        "Covariance matrix for X and Y. Variances are four and nine and both off-diagonal entries are three.",
        [["Covariance", "X", "Y"], ["X", 4, 3], ["Y", 3, 9]],
        124,
        82,
    )


def reverse():
    """Reversing the prediction direction"""
    d = Drawing(
        355,
        146,
        "Originally we observe X = −2 and predict the square of Y. "
        "Now we observe Y = 3 and predict the square of X.",
    )
    for i, text in enumerate(["Observe", "Predict"]):
        d.label(96 + 175 * i, 17, text, MUTED, bold=True)
    for i, (obs, pred) in enumerate([("X = −2", "Y²"), ("Y = 3", "X²")]):
        c = TEAL if i else BLUE
        y = 58 + 54 * i
        d.rect(41, y - 20, 110, 40, MINT if i else PALE, c, radius=5)
        d.label(96, y, obs, c, 16, True)
        d.arrow(156, y, 231, y, c)
        d.rect(234, y - 20, 74, 40, PAPER, c, radius=5)
        d.label(271, y, pred, c, 18, True)
    return d


def change_magnitude():
    """Two observations of different magnitudes"""
    d = Drawing(
        370,
        126,
        "Two observations on the Y axis, at 3 and at −6. The standard deviation of Y is 3. Both predictions concern the square of X.",
    )
    d.label(186, 17, "Observed Y", MUTED, bold=True)
    d.axis(28, 76, 337, [(x, t) for x, t in [(49, "−6"), (137, "−3"), (225, "0"), (313, "3")]], "Y")
    for t, x, c in [("Previous", 313, BLUE), ("New", 49, TEAL)]:
        d.label(x, 46, t, c, 15, True)
        d.line(x, 58, x, 76, c, 2)
        d.dot(x, 76, 5, c)
    return d


def bottler():
    """Filling error limits"""
    d = Drawing(
        382,
        167,
        "The filling error has acceptable endpoints at minus 3 and plus 3 milliliters. Each bottle has standard deviation 9 milliliters. The target coverage is 98 percent.",
    )
    d.label(191, 18, "Error in the average fill (mL)", BLUE, 16, True)
    d.rect(93, 41, 196, 31, MINT)
    d.line(27, 73, 354, 73, MUTED)
    for x, t in [(93, "−3"), (191, "0"), (289, "3")]:
        d.line(x, 42 if x != 191 else 67, x, 81, TEAL, 2)
        d.label(x, 98, t, TEAL, bold=True)
    d.label(191, 138, "σ = 9 mL     •     Coverage ≥ 98%", BLUE, 16, True)
    return d


def precision():
    """Study sizes and tolerances"""
    from .drawing import table

    return table(
        "The original study used 16 independent readings with a tolerance of 3 grams. The new study uses 64 readings and a tolerance of 2 grams. The standard deviation is 8 grams per reading.",
        [("Study", "Readings", "Tolerance"), ("First", 16, "3 g"), ("Second", 64, "2 g")],
        heading=96,
        cell=115,
    )
