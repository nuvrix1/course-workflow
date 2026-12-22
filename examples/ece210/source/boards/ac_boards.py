"""Time-domain and frequency-domain boards for the AC and Fourier lessons."""

from math import cos, exp, hypot, pi, sin, sqrt, tau

from board import text_font

INK = "#151e26"
BLUE = "#005fb5"
RED = "#ac3521"
GREEN = "#007558"
GRAY = "#68727b"
GUIDE = "#c3ced6"


_font = text_font


def text(d, x, y, t, c=INK, anchor="mm", size=23, bold=False):
    d.text((x, y), str(t), fill=c, font=_font(size, bold), anchor=anchor)


def line(d, a, b, c=INK, w=3):
    d.line((a, b), fill=c, width=w)


def arrow(d, a, b, c=INK, w=4, head=15):
    x, y = b
    length = hypot(x - a[0], y - a[1])
    if length < 2:
        return
    dx, dy = (x - a[0]) / length, (y - a[1]) / length
    h = min(head, length)
    line(d, a, (x - h * dx * 0.5, y - h * dy * 0.5), c, w)
    d.polygon(
        [
            (x, y),
            (x - h * dx + dy * h * 0.45, y - h * dy - dx * h * 0.45),
            (x - h * dx - dy * h * 0.45, y - h * dy + dx * h * 0.45),
        ],
        fill=c,
    )


def dot(d, xy, c=BLUE, r=7):
    x, y = xy
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def dashed(d, a, b, c=GRAY):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    n = max(1, round(hypot(dx, dy) / 14))
    for i in range(n):
        line(
            d,
            (x + i * dx / n, y + i * dy / n),
            (x + (i + 0.6) * dx / n, y + (i + 0.6) * dy / n),
            c,
            2,
        )


class Plot:
    def __init__(self, d, box, domain, ticks, xlabel, ylabel):
        self.d, self.box, self.domain = d, box, domain
        left, t, r, b = box
        x0, x1, y0, y1 = domain
        zero = self(0, 0)[1]
        for x, label in ticks[0]:
            xx, _ = self(x, 0)
            line(d, (xx, t), (xx, b), GUIDE, 1)
            text(d, xx, b + 22, label, size=21)
        for y, label in ticks[1]:
            _, yy = self(0, y)
            line(d, (left, yy), (r, yy), GUIDE, 1)
            text(d, left - 12, yy, label, anchor="rm", size=21)
        arrow(d, (left, b), (left, t - 12), INK, 2, 12)
        arrow(d, (left, zero), (r + 14, zero), INK, 2, 12)
        text(d, left, t - 39, ylabel, anchor="lm", bold=True)
        text(d, r, b + 56, xlabel, anchor="rm")

    def __call__(self, x, y):
        left, t, r, b = self.box
        x0, x1, y0, y1 = self.domain
        return left + (r - left) * (x - x0) / (x1 - x0), b - (b - t) * (y - y0) / (y1 - y0)

    def trace(self, fn, c, p=1, start=0, end=None, marker=True):
        if end is None:
            end = self.domain[1]
        end = start + (end - start) * p
        n = max(2, int(abs(self(end, 0)[0] - self(start, 0)[0]) * 0.7))
        xs = [start + (end - start) * i / n for i in range(n + 1)]
        points = [self(x, fn(x)) for x in xs]
        self.d.line(points, fill=c, width=5, joint="curve")
        if marker and p < 1:
            dot(self.d, points[-1], c)


def ticks(*args):
    return [(a, str(a).replace("-", "−")) for a in args]


def rc(d, s, p):
    # Matched decay constants, RC = 1 second. Stop at the crossing for prediction.
    g = Plot(
        d,
        (85, 77, 886, 391),
        (0, 2, 0, 4.3),
        (ticks(0, 0.5, 1, 1.5, 2), ticks(1, 2, 3, 4)),
        "Time (s)",
        "Voltage (V)",
    )
    if s or p:
        text(d, 850, 36, "RC = 1 s", anchor="rm")
    text(d, 670, 147, "Capacitor", BLUE, "lm", 26, True)
    line(d, (605, 147), (653, 147), BLUE, 5)

    def vi(t):
        return 4 * exp(-t)

    def vc(t):
        return t * vi(t)

    dot(d, g(0, 0))
    if not s and p < 0.25:
        return
    text(d, 670, 102, "Source", RED, "lm", 26, True)
    line(d, (605, 102), (653, 102), RED, 5)
    g.trace(vi, RED, 1 if s else (p - 0.25) / 0.75)
    if s and (s>1 or p):
        t = max(0, p - 0.5) if s == 1 else 0.5 + 0.5 * p
        g.trace(vc, BLUE, end=t, marker=False)
        if t < 1:
            # Offset the initial gap so the arrow doesn't overwrite the y axis.
            x = max(0.035, t)
            arrow(d, g(x, vc(t)), g(x, vi(t)), GREEN, 4)
            dot(d, g(t, vi(t)), RED)
            dot(d, g(t, vc(t)), BLUE)
        else:
            dashed(d, g(1, 0), g(1, vc(1)))
            dot(d, g(1, vc(1)), GREEN, 9)


def phasors(d, s, p, lead):
    # First compare the peak times. Add just one arrow at a time.
    if not lead:
        g = Plot(
            d,
            (515, 97, 904, 381),
            (0, 1, -5.35, 5.35),
            ([(0, "0"), (0.25, "¼"), (0.5, "½"), (0.75, "¾"), (1, "1")], ticks(-5, 0, 5)),
            "Cycles",
            "Voltage (V)",
        )
        if s or p >= 0.5:
            g.trace(lambda t: 3 * cos(tau * t), GREEN)
            g.trace(lambda t: 4 * sin(tau * t), RED)
        if s == 1 and p:
            for t, v, c in [(0, 3, GREEN), (0.25, 4, RED)]:
                dashed(d, g(t, 0), g(t, v), c)
                dot(d, g(t, v), c)
        if s == 4 and p:
            g.trace(lambda t: 3 * cos(tau * t) + 4 * sin(tau * t), BLUE)
            dot(d, g(0, 3), BLUE, 9)
        if not s and p <= 0.5:
            return

    x, y = (336, 365) if lead else (104, 114)
    dx, dy = (250, -250) if lead else (192, 256)
    arrow(d, (x - 65, y), (x + 320, y), INK, 2)
    arrow(d, (x, 424), (x, 45), INK, 2)
    text(d, x + 14, 38, "Im", anchor="lm")
    text(d, x + 307, y + 23 if lead else y - 24, "Re")
    a = 1 if s else p if lead else (p - 0.5) * 2
    arrow(d, (x, y), (x + a * dx, y), GREEN, 6, 20)
    if a > 0:
        text(
            d,
            x + dx / 2,
            y + (31 if lead else -32),
            "2 V" if lead else "3 V",
            GREEN,
            "mm",
            25,
            True,
        )
    if s >= 1:
        b = 1 if s > 1 else p if lead else max(0, (p - 0.5) * 2)
        if b > 0:
            arrow(d, (x + dx, y), (x + dx, y + dy * b), RED, 6, 20)
            text(d, x + dx + 20, y + dy / 2, "2 V" if lead else "4 V", RED, "lm", 25, True)
    if s >= 2:
        q = 1 if s > 2 else min(1, p * 2) if lead else p
        arrow(d, (x, y), (x + dx * q, y + dy * q), BLUE, 6, 20)
    angle = p >= 0.5 if lead else s > 3 or (s == 3 and p == 1)
    if s >= 2 and angle:
        r = 65
        d.arc((x - r, y - r, x + r, y + r), -45 if lead else 0, 0 if lead else 53.13, BLUE, 4)
        text(d, x + 116, y + (-35 if lead else 42), "45°" if lead else "−53.1°", BLUE)
    length = p == 1 if lead else s > 3 or (s == 3 and p >= 0.5)
    if s >= 2 and length:
        text(
            d, x + 50, y + (-155 if lead else 166), "2√2 V" if lead else "5 V", BLUE, "mm", 26, True
        )
    if s == 4 and p == 1:
        dot(d, (x + dx, y), GREEN, 9)
        line(d, (x, y), (x + dx, y), GREEN, 7)


def reactance(d, s, p):
    # The comparison is qualitative. No additional normalizing equation is needed.
    g = Plot(
        d,
        (105, 81, 871, 386),
        (0, 3, 0, 3.25),
        ([], []),
        "Angular frequency ω (rad/s)",
        "Reactance magnitude |X| (Ω)",
    )
    text(d, 585, 127, "Inductor", BLUE, "mm", 26, True)
    g.trace(lambda x: x, BLUE, 1 if s else p)
    if s:
        text(d, 698, 299, "Capacitor", RED, "mm", 26, True)
        if s == 2 or p:
            g.trace(lambda x: 1 / x, RED, 1 if s == 2 else p, start=1 / 3.25)
    if s == 2 and p:
        dashed(d, g(1, 0), g(1, 1))
        dot(d, g(1, 1), GREEN, 9)


def power(d, s, p):
    # The port stays fixed while the capacitive load and then the peak are identified.
    x, y = 75, 143
    line(d, (x, y), (x, 352))
    line(d, (x, 352), (365, 352))
    d.ellipse((x - 34, 213, x + 34, 281), fill="white", outline=INK, width=3)
    d.line([(x - 22 + k, 247 - 12 * sin(k * tau / 44)) for k in range(45)], fill=INK, width=3)
    line(d, (x, y), (119, y))
    d.line([(119, y)] + [(125 + 10 * i, y - 12 * (-1) ** i) for i in range(8)] + [(201, y)], INK, 4)
    line(d, (201, y), (226, y))
    for a in range(4):
        i = 226 + a * 24
        d.arc((i, y - 19, i + 24, y + 19), 180, 360, BLUE, 4)
    line(d, (322, y), (365, y))
    if s or p == 1:
        text(d, 159, 99, "4 Ω", INK, "mm", 24, True)
        text(d, 275, 99, "+j3 Ω", BLUE, "mm", 24, True)
    if s or p >= 0.5:
        text(d, 130, 247, "10 V RMS", anchor="lm")
    dot(d, (365, y), INK, 6)
    dot(d, (365, 352), INK, 6)
    if s > 1 or (s == 1 and p):
        line(d, (365, y), (365, 198))
        line(d, (365, 352), (365, 325))
        for yy in [198, 213]:
            line(d, (339, yy), (391, yy), RED, 5)
        line(d, (365, 213), (365, 239))
        d.line(
            [(365, 239)] + [(365 + 12 * (-1) ** i, 247 + 10 * i) for i in range(8)] + [(365, 325)],
            GREEN,
            4,
        )
        text(d, 317, 205, "−j3 Ω", RED, "rm", 24, True)
        text(d, 322, 291, "4 Ω" if s > 2 or s == 2 and p >= 0.7 else "R", GREEN, "rm", 24, True)
    if s > 3 or (s == 3 and p):
        arrow(d, (310, 352), (160, 352), GREEN, 5)
        text(d, 214, 397, "1.25 A RMS", GREEN, "mm", 24, True)
    if s > 2 or (s == 2 and p):
        g = Plot(
            d,
            (505, 94, 902, 375),
            (0, 20, 0, 7),
            (ticks(0, 4, 8, 12, 16, 20), ticks(2, 4, 6)),
            "Load resistance (Ω)",
            "Load power (W)",
        )

        def fn(r):
            return 100 * r / (4 + r) ** 2

        g.trace(fn, BLUE)
        if s > 2 or p >= 0.7:
            dashed(d, g(4, 0), g(4, fn(4)))
            dot(d, g(4, fn(4)), GREEN, 8)
        if s == 4 and p:
            dashed(d, g(4, 6.25), g(15, 6.25), GREEN)
            text(d, 727, 89, "6.25 W", GREEN, "mm", 25, True)


def rms(d, s, p):
    # Compare both instruments on the same physical scales for a full cycle.
    amp = sqrt(2) if s < 2 or not p else 1
    for i in range(2):
        if i and not s and p < 1:
            break
        # Leave room for cycle ticks even when the current is shown alone.
        lift = i * 210
        g = Plot(
            d,
            (100, 64 + lift, 705, 182 + lift),
            (0, 1, 0, 16) if i else (0, 1, -1.6, 1.6),
            (
                [(0, "0"), (0.5, "½"), (1, "1")],
                ticks(0, 8, 16) if i else ticks(-1, 0, 1),
            ),
            "Cycles",
            "Power (W)" if i else "Current (A)",
        )
        if i:
            g.trace(lambda t: 8 * (amp * sin(t * tau)) ** 2, BLUE)
            if s and p == 1:
                y = 4 * amp**2
                dashed(d, g(0, y), g(1, y), GREEN)
                text(d, 815, 314, "Average", GREEN)
                text(d, 815, 357, f"{y:g} W", GREEN, "mm", 32, True)
        else:
            if s or p:
                g.trace(lambda t: amp * sin(t * tau), RED)
            if s and p:
                if s>1 or p>=.5:
                    text(d, 815, 116, "8 Ω", INK, "mm", 29, True)
                text(d, 815, 159, "1 A RMS" if s == 1 else "1 A peak", RED, "mm", 23, True)


def resonance(d, s, p):
    g = Plot(
        d,
        (112, 81, 897, 390),
        (0, 3, 0, 1.1),
        ([], [(0, "0"), (0.5, "½"), (1, "1")]),
        "Angular frequency ω (rad/s)",
        "Current relative to peak",
    )

    def fn(x):
        return x / hypot(x, 2 * (x * x - 1))

    # Follow the low end, then continue through the peak. Hold at each extreme.
    x = 0.48 * p if s == 0 else 0.48 + 2.52 * min(1, 2 * p) if s == 1 else 3
    if x:
        g.trace(fn, BLUE, x / 3)
    if s == 1 and p == 1:
        dot(d, g(3, fn(3)), RED, 8)
    elif s == 2 and p:
        dashed(d, g(1, 0), g(1, 1))
        dot(d, g(1, 1), GREEN, 9)
        text(d, 472, 141, "Resonance", GREEN, "lm", 25, True)


def corner(d, s, p):
    g = Plot(
        d,
        (426, 92, 909, 382),
        (0, 2, -2.3, 2.3),
        (ticks(0, 1, 2), ticks(-2, 0, 2)),
        "Cycles",
        "Voltage (V)",
    )
    if not s and not p:
        return
    if s or p>=2/3:
        g.trace(lambda t: 2 * cos(tau * t), GRAY)
    if s < 2 or (s == 2 and not p):
        x, y = 61, 122
        line(d, (x, y), (x, 316))
        line(d, (x, 316), (302, 316))
        d.ellipse((x - 32, 187, x + 32, 251), fill="white", outline=INK, width=3)
        d.line([(x - 22 + k, 219 - 12 * sin(k * tau / 44)) for k in range(45)], fill=INK, width=3)
        line(d, (x, y), (120, y))
        d.line(
            [(120, y)] + [(126 + 10 * i, y - 12 * (-1) ** i) for i in range(8)] + [(202, y)], INK, 4
        )
        line(d, (202, y), (302, y))
        line(d, (302, y), (302, 207))
        line(d, (302, 232), (302, 316))
        output = BLUE if s or p == 1 else INK
        for h in [207, 232]:
            line(d, (260, h), (344, h), output, 5)
        text(d, 310, 265, "C", output, "lm", 25, True)
        text(d, 161, 83, "R", INK, "mm", 25, True)
        if s or p >= 2/3:
            text(d, 36, 167, "2 V", GRAY, "mm", 22)
        if output == BLUE:
            text(d, 245, 166, "+", BLUE, "mm", 26)
            text(d, 245, 268, "−", BLUE, "mm", 26)
            text(d, 231, 218, "Output", BLUE, "rm", 22)
        if s == 1 and p == 1 or s == 2:
            text(d, 177, 370, "|Xc| = R", INK, "mm", 24, True)
        return

    # Equal legs meet at a right angle. Keep the 2 V reference horizontal.
    q = p if s == 2 else 1
    text(d, 188, 68, "Peak voltages", INK, "mm", 23, True)
    arrow(d, (52, 206), (330, 206), GRAY, 5, 19)
    text(d, 189, 173, "2 V", GRAY, "mm", 23, True)
    u, v = min(1, 2 * q), max(0, 2 * q - 1)
    arrow(d, (52, 206), (52 + 139 * u, 206 + 139 * u), BLUE, 6, 19)
    arrow(d, (191, 345), (191 + 139 * v, 345 - 139 * v), RED, 6, 19)
    text(d, 64, 321, "C", BLUE, "mm", 25, True)
    if v:
        text(d, 316, 321, "R", RED, "mm", 25, True)
        d.line([(175, 329), (191, 313), (207, 329)], fill=INK, width=3)
    if s >= 3:
        if s == 4 or p >= 0.5:
            text(d, 188, 398, "1.41 V each", BLUE, "mm", 24, True)
        if s == 4 or p == 1:
            g.trace(lambda t: sqrt(2) * cos(tau * t - pi / 4), BLUE)
    if s == 4 and p:
        d.arc((4, 158, 100, 254), 0, 45, BLUE, 4)
        text(d, 159, 246, "−45°", BLUE, "mm", 22)
        if p == 1:
            x1, y1 = g(1, 2)
            x2, y2 = g(1.125, sqrt(2))
            dashed(d, (x1, 80), (x1, y1))
            dashed(d, (x2, 80), (x2, y2))
            dot(d, (x1, y1), GRAY)
            dot(d, (x2, y2), BLUE)
            arrow(d, (x1, 85), (x2, 85), GREEN, 4, 12)
            text(d, x2 + 17, 74, "T / 8", GREEN, "lm", 24, True)


def tones(d, s, p):
    for i in range(2):
        if s < i or i == 1 and s == i and p < 0.5:
            break
        g = Plot(
            d,
            (137, 77 + 211 * i, 871, 185 + 211 * i),
            (0, 1.25, -1.25, 1.25),
            ([(0, "0"), (0.5, "0.5"), (1, "1")], ticks(-1, 1)),
            "Time (s)",
            f"Amplitude ({2 + i} Hz tone)" if s or p else "Amplitude",
        )
        if not s and p < 0.5:
            return

        def fn(t, n=2 + i):
            return cos(n * tau * t)

        c = RED if i else BLUE
        g.trace(fn, c)
        if s > i or p == 1:
            x = 0.5 if s < 2 else 0.5 + 0.5 * p
            dashed(d, g(x, -1.25), g(x, 1.25), GREEN)
            dot(d, g(x, fn(x)), GREEN, 8)
            dot(d, g(0, 1), c, 6)


def mean(d, s, p):
    if s==2 and not p:
        s,p=1,1
    g = Plot(
        d,
        (94, 76, 884, 386),
        (0, 4, -1.5, 3.5),
        (ticks(0, 1, 2, 3, 4), ticks(-1, 0, 1, 2, 3)),
        "Time (s)",
        "Voltage (V)",
    )
    high, low = (3, -1) if s == 2 else (2, 0)
    if not s and not p:
        return
    if s == 1 and p >= 0.5 or s == 2 and p == 1:
        # Shade exactly one period so the area has the period used in the caption.
        for i, top in enumerate([high, low]):
            if not top:
                continue
            x1, y1 = g(i, top)
            x2, y2 = g(i + 1, 0)
            d.rectangle(
                (x1 + 1, min(y1, y2), x2 - 1, max(y1, y2)), fill="#d2e6fa" if top > 0 else "#ffdccc"
            )
    # Name each level before drawing its part of the cycle. Keep the first
    # cycle in place until the text calls for the repetition.
    count = 4
    if s == 0 and p < 1:
        count = 1 if p < .5 else 2
    elif s == 2 and p < .5:
        count = 1
    for i in range(count):
        y = high if i % 2 == 0 else low
        line(d, g(i, y), g(i + 1, y), BLUE, 5)
        if i:
            line(d, g(i, low), g(i, high), BLUE, 5)
    if s == 1 and p == 1:
        dashed(d, g(0, 1), g(4, 1), GREEN)
        text(d, 595, 39, "Mean = 1 V", GREEN, bold=True)


def harmonics(d, s, p):
    if s == 3:
        h = Plot(
            d,
            (115, 90, 883, 381),
            (0, 8, 0, 1.5),
            (ticks(0, 1, 2, 3, 4, 5, 6, 7), [(0, "0")]),
            "Harmonic number",
            "Sine amplitude",
        )
        if p:
            x1, y1 = h(0, 1.5)
            x2, y2 = h(2, 0)
            if p == 1:
                d.rectangle((x1 + 1, y1, x2, y2 - 2), fill="#e1f1e9")
            dashed(d, h(2, 0), h(2, 1.5), GREEN)
            text(d, x2 + 68, 50, "Cutoff", GREEN, "lm", 24, True)
            arrow(d, (x2 + 54, 53), (x2, 86), GREEN, 3)
        for k in [1, 3, 5, 7]:
            top = h(k, 4 / (k * pi))
            c = GRAY if p < 1 else BLUE if k == 1 else RED
            line(d, h(k, 0), top, c, 6)
            dot(d, top, c, 8)
        return

    g = Plot(
        d,
        (100, 86, 869, 385),
        (0, 1, -1.6, 1.6),
        ([(0, "0"), (0.25, "¼"), (0.5, "½"), (0.75, "¾"), (1, "1")], ticks(-1, 0, 1)),
        "Cycles",
        "Amplitude",
    )
    if s == 1:
        for a, b, y, c in [(0, 0.5, 1, "#d0e7fc"), (0.5, 1, -1, "#ffdace")]:
            x1, y1 = g(a, y)
            x2, y2 = g(b, 0)
            d.rectangle((x1 + 1, min(y1, y2), x2, max(y1, y2)), fill=c)
            text(
                d,
                *g((a + b) / 2, y / 2),
                "+" if y > 0 else "−",
                BLUE if y > 0 else RED,
                size=38,
                bold=True,
            )
        line(d, g(0, 0), g(1, 0), INK, 2)

    t = p if not s else 1
    line(d, g(0, 1), g(min(t, 0.5), 1), GRAY, 5)
    if t >= 0.5:
        line(d, g(0.5, 1), g(0.5, -1), GRAY, 5)
        line(d, g(0.5, -1), g(t, -1), GRAY, 5)
    if s == 2 and p == 1:
        g.trace(lambda t: 4 / (3 * pi) * sin(3 * tau * t), RED)
        text(d, 676, 47, "3rd harmonic", RED, bold=True)
    if s == 2 and p:
        text(d, 393, 47, "Fundamental", BLUE, bold=True)
    if s in (2, 4) and p:
        g.trace(lambda t: 4 / pi * sin(tau * t), BLUE)
    if s == 4 and p == 1:
        tip = g(0.25, 4 / pi)
        dot(d, tip, BLUE)
        text(d, tip[0] + 45, tip[1] - 35, "1.27", BLUE, "lm", 24, True)
        arrow(d, (tip[0] + 41, tip[1] - 25), (tip[0] + 5, tip[1] - 4), BLUE, 3)


def mean_square(d, s, p):
    # Change the waveform first. Introduce the new mean square in a separate step.
    amp = 2 if s == 2 and p >= 0.4 else 4
    g = Plot(
        d,
        (77, 91, 497, 374),
        (0, 1, -2.8, 6.8),
        ([(0, "0"), (0.5, "½"), (1, "1")], ticks(-2, 0, 2, 4, 6)),
        "Cycles",
        "Voltage (V)",
    )
    if s or p >= 0.5:
        g.trace(lambda t: 2 + amp * cos(tau * t), BLUE)
    if s or p == 1:
        dashed(d, g(0, 2), g(1, 2), GREEN)
        text(d, 248, 142, "DC = 2 V", GREEN, bold=True)
    if s == 0 or s == 1 and not p:
        return
    h = Plot(
        d,
        (608, 91, 891, 374),
        (0, 3, 0, 10),
        ([(0.8, "DC"), (2.15, "Cosine")], ticks(0, 2, 4, 6, 8)),
        "Signal component",
        "Mean square (V²)",
    )
    values = (4, amp**2 / 2)
    for x, y, c in zip([0.8, 2.15], values, [GREEN, BLUE]):
        if x > 1 and s == 2 and 0.4 <= p < 0.7:
            continue
        h0 = h(x - 0.31, y)
        h1 = h(x + 0.31, 0)
        d.rectangle((*h0, *h1), fill=c)
        if s == 2 or p == 1:
            text(d, h(x, 0)[0], h0[1] - 19, f"{y:g}", c, bold=True)
    if p == 1 or s == 2 and p == 0:
        text(d, 751, 92, f"Total  {sum(values):g} V²", INK, bold=True)


def draw(pen, key, step, progress):
    boards = {
        "u05-overview": rc,
        "u05": lambda d, s, p: phasors(d, s, p, False),
        "u05-summary": lambda d, s, p: phasors(d, s, p, True),
        "u06-overview": reactance,
        "u06": power,
        "u06-summary": rms,
        "u07-overview": resonance,
        "u07": corner,
        "u07-summary": tones,
        "u08-overview": mean,
        "u08": harmonics,
        "u08-summary": mean_square,
    }
    boards[key](pen, step, progress)
