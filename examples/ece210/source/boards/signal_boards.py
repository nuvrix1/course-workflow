"""Animated teaching diagrams for ECE 210, units 9 to 11."""
from math import cos, exp, pi
from board import text_font


INK = "#141d28"
BLUE = "#0668b2"
TEAL = "#067868"
RED = "#b83230"
ORANGE = "#c05706"
MUTED = "#586a7a"
FAINT = "#a7b9c9"
ICE = "#e5f1ff"
MINT = "#bceadd"
ROSE = "#f9c9c2"
GOLD = "#fff0c8"


font = text_font


def num(x):
    return f"{0 if abs(x)<.005 else x:.2f}".rstrip("0").rstrip(".").replace("-", "−")


class Board:
    def __init__(self, pen):
        self.pen = pen

    def text(self, x, y, text, color=INK, size=24, anchor="mm", bold=False):
        self.pen.text((x, y), text, color, font(size, bold), anchor=anchor)

    def line(self, points, color=INK, width=4):
        self.pen.line(points, fill=color, width=width, joint="curve")

    def dot(self, x, y, color, r=7):
        self.pen.ellipse((x-r, y-r, x+r, y+r), color)

    def axis(self, x0, y, x1, title, ticks=()):
        self.line([(x0, y), (x1, y)], INK, 2)
        self.pen.polygon([(x1, y), (x1-12, y-6), (x1-12, y+6)], INK)
        self.text(944, y+25, title, INK, 22, "rm")
        for x, label in ticks:
            self.line([(x, y-6), (x, y+6)], INK, 2)
            self.text(x, y+25, str(label), INK, 22)

    def ordinate(self, x, top, bottom, title, ticks=(), color=INK):
        self.line([(x, bottom), (x, top)], INK, 2)
        self.pen.polygon([(x, top), (x-6, top+12), (x+6, top+12)], INK)
        center = max(x, 16+font(24, True).getlength(title)/2)
        self.text(center, top-26, title, color, 24, bold=True)
        for y, label in ticks:
            self.line([(x-6, y), (x+6, y)], INK, 2)
            self.text(x-15, y, str(label), color, 23, "rm")

    def guide(self, x, y0, y1, color=FAINT):
        for y in range(int(min(y0, y1)), int(max(y0, y1)), 12):
            self.line([(x, y), (x, min(y+6, max(y0, y1)))], color, 2)

    def span(self, x0, x1, y, label, color=INK):
        self.line([(x0, y), (x1, y)], color, 3)
        for x, d in ((x0, 1), (x1, -1)):
            self.pen.polygon([(x, y), (x+12*d, y-6), (x+12*d, y+6)], color)
        self.text((x0+x1)/2, y-23, label, color, 23, bold=True)

    def stem(self, x, y, height, color, label="", width=5):
        self.line([(x, y), (x, y-height)], color, width)
        self.dot(x, y-height, color, width+2)
        if label:
            self.text(x, y-height-26, label, color, 23, bold=True)

    def box(self, x0, x1, y, height, color, fill):
        self.pen.rectangle((x0, y-height, x1, y), fill)
        self.line([(x0, y), (x0, y-height), (x1, y-height), (x1, y)], color, 5)


def time_scale(b, step, p):
    # Stretch first. Move the spectral peak only after naming its original frequency.
    origin = 370
    b.ordinate(origin, 47, 205, "Pulse amplitude", color=BLUE)
    b.axis(60, 123, 917, "t (s)")
    for t in (0, 3) if step == 2 else (0,):
        x = origin+52*t
        if t:
            b.guide(x, 44, 207)
        b.text(x, 224, str(t), MUTED, 23)

    def packet(scale, delay, color, width):
        trace = []
        for i in range(66, 895):
            t = ((i-origin)/52-delay)/scale
            trace.append((i, 123-58*exp(-t*t/2)*cos(6*t)))
        b.line(trace, color, width)

    if step == 0:
        if p > 0:
            packet(1, 0, FAINT, 3)
        packet(1+p, 0, BLUE, 5)
        return
    if step == 2 and p > 0:
        packet(2, 0, FAINT, 3)
    packet(2, 3*p if step == 2 else 0, BLUE, 5)

    # Only the positive frequencies of the real pulse are shown.
    b.ordinate(108, 300, 410, "Magnitude", color=TEAL)
    b.axis(93, 410, 921, "ω (rad/s)", [(108+74*i, str(i)) for i in (0, 3, 6, 9)])
    scale = (1 if p<1 else 2) if step == 1 else 2
    for k, color, width in ((1, FAINT, 3), (scale, TEAL, 5)):
        b.line([(108+i, 410-52*k*exp(-.5*(k*i/74-6)**2)) for i in range(781)], color, width)
    peak = 108+74*6/scale
    b.guide(peak, 410-52*scale, 410, TEAL)
    b.dot(peak, 410-52*scale, TEAL)
    if step>1 or p:
        b.text(peak, 380-52*scale, f"{num(6/scale)} rad/s", TEAL, 24, bold=True)


def energy(b, step, p):
    def x(f):
        return 469+90*f

    top, base = 137, 351
    b.ordinate(81, 75, base, "|X(f)|²", [(top, 1)] if step or p else [])
    if step or p:
        b.box(x(-4), x(4), base, base-top, BLUE, ICE)
    b.axis(47, base, 925, "f (Hz)", [(x(f), num(f)) for f in range(-4, 5)])
    if step == 1 and p:
        b.span(x(-4), x(4), 96, "8 Hz", BLUE)
        if p == 1:
            for f in range(-3, 4):
                b.guide(x(f), top+4, base)
    if step < 2:
        return

    # Show just the edge markers during the prediction. The target area
    # appears as a filled region only after the width has been worked out.
    radius = 1.5*p if step == 2 else 1.5+1.5*p if step == 3 else 3
    if step == 4:
        for start in (-4, 3):
            b.pen.rectangle((x(start)+3, top+4, x(start+1)-3, base-2), ROSE)
            b.text(x(start+.5), 242, "1", RED, 26, bold=True)
    if step == 4 or (step == 3 and p):
        b.pen.rectangle((x(-radius), top+4, x(radius), base-2), MINT)
    if radius:
        b.guide(x(0), top+2, base, MUTED)
        for edge in (-radius, radius):
            b.line([(x(edge), top-10), (x(edge), base)], TEAL, 5)
    if step == 3 and p == 0:
        b.span(x(-radius), x(0), 96, "B", TEAL)
        b.span(x(0), x(radius), 96, "B", TEAL)
    elif radius == 3:
        b.span(x(-3), x(3), 96, "6 Hz", TEAL)


def bandwidth(b, step, p):
    def x(f):
        return 107+102*(f-2)

    apex = 5+(max(0,(p-.2)/.8) if step == 2 else 0)
    b.ordinate(68, 53, 367, "Power density", [(354-70*v, v) for v in (0, 2, 4)])
    triangle = [(x(apex-3), 354), (x(apex), 74), (x(apex+3), 354)]
    b.pen.polygon(triangle, ICE)
    b.line(triangle, BLUE, 5)
    b.dot(x(apex), 74, BLUE)
    b.axis(56, 354, 920, "f (kHz)", [(x(i), i) for i in range(2, 10)])
    if step or p:
        b.line([(68, 214), (68+770*(p if step == 0 else 1), 214)], RED, 4)
    if step == 0:
        return
    for sign in (-1, 1):
        if step == 1 and p < (.5 if sign == -1 else 1):
            continue
        f = apex+sign*1.5
        b.guide(x(f), 214, 354, RED)
        b.dot(x(f), 214, RED, 8)
        if apex == 5:
            b.text(x(f)+10*sign, 183, num(f), RED, 24, "lm" if sign == 1 else "rm", True)
    if step == 2 and p:
        b.span(x(apex-1.5), x(apex+1.5), 442, "3 kHz", TEAL)


def translated_bands(b, step, p):
    # Draw the copies at their actual locations. Intermediate frequencies
    # between baseband and the carrier do not occur in this example.
    hz = step == 2
    unit, w, fc = ("Hz", 300, 2000) if hz else ("kHz", 2, 10)

    def x(f):
        return 480+f*(.16 if hz else 31)

    b.ordinate(77, 50, 173, "Input magnitude", color=BLUE)
    if step or p:
        b.box(x(-w), x(w), 173, 113, BLUE, ICE)
    b.axis(45, 173, 913, f"f ({unit})", [(x(i), num(i)) for i in (-w, 0, w)] if step or p else [])
    if step == 0:
        if p == 1:
            b.span(x(-w), x(w), 284, "4 kHz", BLUE)
        return
    if hz:
        if p:
            b.axis(45, 397, 913, "f (Hz)", [(x(0), "0"), (x(fc), "2,000")])
            b.guide(x(fc), 302, 397, TEAL)
            b.text(x(fc), 275, "Carrier", TEAL, 24, bold=True)
        return

    b.ordinate(77, 281, 404, "Output magnitude", color=TEAL)
    ticks = [(x(0), "0")]
    for sign, color, fill in [(1, TEAL, MINT), (-1, ORANGE, GOLD)]:
        if p < (.2 if sign == 1 else .8):
            continue
        center = sign*fc
        ticks.append((x(center), num(center)))
        b.box(x(center-w), x(center+w), 404, 57, color, fill)
        if p == 1:
            b.text(x(center), 375, "½", INK, 25, bold=True)
    if p == 1:
        b.text(480, 118, "1", INK, 25, bold=True)
    for f, trigger in [(8, .4), (12, .6)]:
        if p >= trigger:
            b.text(x(f), 317, str(f), TEAL, 24, bold=True)
    b.axis(45, 404, 913, "f (kHz)", ticks)


def tones(b, step, p):
    def x(f):
        return 106+53*f

    b.ordinate(x(0), 53, 165, "Amplitude", color=BLUE)
    b.text(929, 27, "Input cosines", BLUE, 25, "rm", True)
    inputs = [f for f in (3, 10) if step or p >= (.5 if f == 3 else 1)]
    b.axis(77, 165, 923, "f (kHz)", [(x(f), str(f)) for f in [0]+inputs])
    for f in inputs:
        b.stem(x(f), 165, 95, BLUE, "1")
    if step < 2:
        return

    filtered = step == 4 and p == 1
    b.ordinate(x(0), 262, 400, "Amplitude", color=TEAL)
    b.text(929, 236, "Filtered output" if filtered else "Product", TEAL, 25, "rm", True)
    ticks = [0]
    if step == 4 and p:
        b.box(x(6), x(8), 400, 116, TEAL, MINT)
        b.text(x(7), 253, "Passband", TEAL, 22, bold=True)
        ticks.extend([6, 8])
    if step > 2 or p:
        b.stem(x(7), 400, 48, TEAL, "½")
        ticks.append(7)
    if (step == 3 and p) or (step == 4 and not filtered):
        b.stem(x(13), 400, 48, ORANGE, "½")
        ticks.append(13)
    if step == 3 and p == 1:
        b.guide(x(10), 210, 399)
        b.span(x(7), x(10), 283, "3 kHz", TEAL)
        b.span(x(10), x(13), 283, "3 kHz", ORANGE)
    b.axis(77, 400, 923, "f (kHz)", [(x(f), str(f)) for f in ticks])


def stations(b, step, p):
    # Both candidates have the same separation from the oscillator.
    oscillator = 466
    b.axis(60, 301, 909, "f (kHz)")
    if step or p:
        b.stem(oscillator, 301, 105, MUTED, "Oscillator")
        b.text(oscillator, 334, "900", MUTED, 25)
    if step or p == 1:
        b.text(480, 417, "Selected difference     100 kHz", INK, 26)
    for stage, x, f, color, label in [(1, 764, "1,000", BLUE, "Desired station"),
                                     (2, 168, "800", ORANGE, "Other station")]:
        if step > stage or (step == stage and p):
            b.stem(x, 301, 105, color, label)
            b.text(x, 334, f, color, 25)
        if step > stage or (step == stage and p == 1):
            b.span(min(x, oscillator), max(x, oscillator), 99, "100 kHz", color)


def signed_window(b, step, p, kind):
    # A single fixed trace and a shaded integration interval. The window
    # moves only on the line that asks the reader to follow an edge.
    overview = kind == "overview"
    summary = kind == "summary"
    magnitude = 2 if summary and (step or p) else 1
    scale = 66 if summary else 97
    left, right = (2, 3) if overview else (1, 2)
    base = 201 if summary else 225

    def x(t):
        return 253+138*t if overview else 312+184*t

    t = None
    if overview:
        if step == 1:
            # Reflect the interval about zero before translating it.
            # Animating the flip as a leftward slide would imply a time shift.
            t = (1 if p < .29 else 0) if p <= .5 else 2*p-1
        elif step == 2:
            # Move the interval first. Keep it fixed while the caption
            # locates the left endpoint one second earlier.
            t = 1 + 1.5*min(1, 2*p)
    elif summary:
        if step == 1 and p:
            t = 1.5
        elif step == 2:
            t = 1.5-p/6
    elif step:
        if step != 1 or p:
            t = (0, 0, .5*p, .5+p, 1.5+p)[step]

    top, bottom = base-scale, base+scale*magnitude
    if t is not None:
        x0, x1 = x(t-1), x(t)
        b.pen.rectangle((x0, 93, x1, 358), GOLD)
        b.line([(x0, 356), (x0, 92), (x1, 92), (x1, 356)], ORANGE, 4)
        if not overview:
            # Color only the part of the signal included in the integral.
            for a, end, y0, y1, fill in [(0, 1, top, base, MINT), (1, 2, base, bottom, ROSE)]:
                lo, hi = max(t-1, a), min(t, end)
                if hi-lo > .04:
                    b.pen.rectangle((x(lo)+3, y0+3, x(hi)-3, y1-3), fill)
        at_balance = summary and step == 2 and p == 1
        if at_balance:
            b.span(x0, x(1), 80, "⅔", TEAL)
            b.span(x(1), x1, 80, "⅓", RED)
        elif summary and p == 1:
            b.span(x0, x(1), 80, "½", TEAL)
            b.span(x(1), x1, 80, "½", RED)
        elif overview and step == 2 and p == .5:
            b.text(x1, 60, num(t), ORANGE, 24, bold=True)
        elif p in (0, 1) or (overview and step == 1 and p <= .5):
            b.text(x0, 60, num(t-1), ORANGE, 24, bold=True)
            b.text(x1, 60, num(t), ORANGE, 24, bold=True)

    ticks = []
    if summary or step or p:
        ticks.append((top, "+1"))
        if step or p != .5:
            ticks.append((bottom, num(-magnitude)))
    b.ordinate(77, 60, 358, "f(τ)" if overview else "x(τ)", ticks, BLUE)
    b.axis(45, base, 919, "τ (s)")
    for i in range(-1, 5 if overview else 4):
        b.line([(x(i), 375), (x(i), 385)], INK, 2)
        b.text(x(i), 409, num(i), INK, 23)
    if step == 0 and p == 0 and not summary:
        return
    points = [(x(-1), base), (x(0), base), (x(0), top), (x(1), top)]
    if step == 0 and p == .5:
        points.append((x(1), base))
    else:
        if overview:
            points.extend([(x(1), base), (x(left), base)])
        points.extend([(x(left), bottom), (x(right), bottom), (x(right), base), (860, base)])
    b.line(points, BLUE, 5)


def draw(pen, key, step, progress):
    b = Board(pen)
    if key.startswith("u11"):
        signed_window(b, step, progress, key.partition("-")[2])
        return
    renderers = {
        "u09-overview": time_scale, "u09": energy, "u09-summary": bandwidth,
        "u10-overview": translated_bands, "u10": tones, "u10-summary": stations,
    }
    renderers[key](b, step, progress)
