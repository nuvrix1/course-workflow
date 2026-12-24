"""Draw the givens for each ECE 210 checkpoint. Run with Python 3, no dependencies."""

from math import atan2, cos, pi, sin
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, indent, tostring

OUT = Path(__file__).resolve().parents[1] / "assets" / "figures"
INK = "#151c27"
BLUE = "#123da8"
MAGENTA = "#b0006a"
GRAY = "#647386"


class Drawing:
    def __init__(self, number, height, description):
        self.number = number
        self.svg = Element("svg", {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": "400", "height": str(height), "viewBox": f"0 0 400 {height}",
            "role": "img", "aria-labelledby": f"cp{number:02}-desc",
            "font-family": "Arial, Liberation Sans, sans-serif",
            "fill": "none", "stroke-linecap": "round", "stroke-linejoin": "round",
        })
        SubElement(self.svg, "desc", id=f"cp{number:02}-desc").text = description

    def add(self, tag, **values):
        return SubElement(self.svg, tag, {k.replace("_", "-"): str(v) for k, v in values.items()})

    def text(self, x, y, s, color=INK, size=17, anchor="middle"):
        self.add("text", x=x, y=y + size * .34, fill=color, text_anchor=anchor,
                 font_size=size).text = str(s)

    def line(self, path, color=INK, width=2.4, dash=None):
        elem = self.add("path", d=path, stroke=color, stroke_width=width)
        if dash:
            elem.set("stroke-dasharray", dash)

    def circle(self, x, y, radius=3.5, color=INK, fill=INK):
        self.add("circle", cx=x, cy=y, r=radius, stroke=color, stroke_width=2, fill=fill)

    def arrow(self, x0, y0, x, y, color=INK, weight=2):
        angle = atan2(y-y0, x-x0)
        self.line(f"M{x0} {y0} L{x} {y}", color, weight)
        coords = [(x - 9 * cos(angle + a), y - 9 * sin(angle + a)) for a in (-.42, .42)]
        points = " ".join(f"{u:.1f},{v:.1f}" for u, v in coords)
        self.add("polygon", points=f"{x},{y} {points}", fill=color, stroke=color)

    def box(self, x, y, w, h, label="", color=BLUE):
        self.add("rect", x=x, y=y, width=w, height=h, stroke=color, stroke_width=2.3)
        if label:
            self.text(x+w/2, y+h/2, label, color)

    def resistor(self, x, y, horizontal=False, color=MAGENTA):
        # North American zigzag, length 60, terminals centered at ±30.
        points = [(0, -30)] + [(8 * (-1)**i, 5*i - 27.5) for i in range(12)] + [(0, 30)]
        points = [(x+b, y+a) if horizontal else (x+a, y+b) for a,b in points]
        self.line("M" + " L".join(f"{u:g} {v:g}" for u, v in points), color, 2.5)

    def wave(self, x0, x1, y, amplitude, cycles, color=BLUE, phase=0, dash=None):
        points = []
        for i in range(201):
            x = x0 + (x1-x0)*i/200
            v = amplitude*cos(2*pi*cycles*i/200+phase)
            points.append(f"{x:.1f} {y-v:.1f}")
        self.line("M" + " L".join(points), color, 2.5, dash)

    def save(self):
        indent(self.svg)
        path = OUT / f"cp{self.number:02}.svg"
        path.write_text(tostring(self.svg, encoding="unicode") + "\n", encoding="utf-8")


def battery():
    d = Drawing(1, 151, "The charger and 3 V battery form a loop. The 1 A arrow points into the battery’s upper, positive terminal.")
    d.line("M72 52 V33 H307 V85 M307 97 V133 H72 V116")
    d.box(23, 52, 98, 64, "Charger")
    d.arrow(163, 33, 217, 33, BLUE, 2.6)
    d.text(190, 14, "1 A", BLUE)
    d.line("M281 85 H333 M294 97 H320", MAGENTA, 3.2)
    d.text(268, 73, "+", MAGENTA, 20)
    d.text(268, 107, "−", MAGENTA, 20)
    d.text(357, 90, "3 V", BLUE, 18)
    d.save()


def parallel():
    d = Drawing(2, 155, "A 6 mA source feeds an upper node shared by two resistors R. Both resistors return to the lower source terminal.")
    d.line("M85 55 V18 H335 V47 M335 107 V136 H85 V99 M210 18 V47 M210 107 V136")
    d.circle(85, 77, 22, BLUE, "none")
    d.arrow(85, 91, 85, 63, BLUE)
    d.text(32, 77, "6 mA", BLUE)
    for y in (18, 136):
        d.circle(210, y, 2.7)
    for x in (210, 335):
        d.resistor(x, 77)
        d.text(x+29, 77, "R", BLUE, 19)
    d.save()


def sensor():
    d = Drawing(3, 193, "The sensor contains a 4 V source in series with 1 kΩ. A voltmeter with 1 kΩ input resistance spans the sensor terminals.")
    d.line("M76 84 V51 H126 M186 51 H309 V83 M309 127 V161 H76 V126")
    d.line("M32 31 H220 V181 H32 Z", GRAY, 1.3, "6 5")
    d.text(126, 14, "Sensor")
    d.circle(76, 105, 21, BLUE, "none")
    d.text(76, 96, "+", BLUE, 17)
    d.text(76, 114, "−", BLUE, 17)
    d.text(126, 105, "4 V", BLUE)
    d.resistor(156, 51, True)
    d.text(156, 78, "1 kΩ", MAGENTA)
    for y in (51, 161):
        d.circle(241, y, 4, INK, "white")
    d.circle(309, 105, 22, BLUE, "none")
    d.text(309, 105, "V", BLUE, 20)
    d.text(363, 105, "1 kΩ", BLUE)
    d.text(285, 78, "+", BLUE)
    d.text(285, 132, "−", BLUE)
    d.save()


def discharge():
    d = Drawing(4, 156, "Two separate discharge loops. Both capacitors C start with 6 V on the upper plate relative to the lower plate. The resistors are R and 2R.")
    for offset, label in ((0, "R"), (195, "2R")):
        left, right = offset+54, offset+151
        d.line(f"M{left} 72 V17 H{right} V47 M{right} 107 V139 H{left} V84")
        d.line(f"M{left-20} 72 h40 M{left-20} 84 h40", MAGENTA, 3)
        d.resistor(right, 77)
        d.text(right+27, 77, label, BLUE)
        d.text(left-36, 78, "C", BLUE, 18)
        d.text(left+29, 56, "+")
        d.text(left+29, 100, "−")
        d.text(left+45, 78, "6 V", BLUE)
    d.save()


def quarter_cycle():
    d = Drawing(5, 203, "Two 1 V peak cosines on common axes. The dashed second wave peaks a quarter period before the solid first wave.")
    d.line("M68 16 V158 M28 37 H371 M28 137 H371", GRAY, 1.2, "4 5")
    d.arrow(68, 156, 68, 10, INK, 1.5)
    d.arrow(22, 87, 389, 87, INK, 1.5)
    d.text(81, 15, "Voltage (V)", INK, 16, "start")
    d.text(22, 37, "1", INK, 16, "end")
    d.text(22, 137, "−1", INK, 16, "end")
    d.text(377, 105, "t", INK, 16)
    d.wave(28, 360, 87, 50, 332/192, BLUE, -2*pi*40/192)
    d.wave(28, 360, 87, 50, 332/192, MAGENTA, pi/2-2*pi*40/192, "7 5")
    d.line("M71 182 H113", BLUE, 2.5)
    d.text(144, 182, "First", BLUE)
    d.line("M213 182 H255", MAGENTA, 2.5, "7 5")
    d.text(300, 182, "Second", MAGENTA)
    d.save()


def rms():
    d = Drawing(6, 198, "A sinusoidal source, 4 Ω resistor, ideal inductor L and ammeter form a series loop. The meter reads 2 A RMS.")
    d.line("M79 66 V33 H165 M225 33 H310 V66 M310 126 V159 H216 M170 159 H79 V112")
    d.resistor(195, 33, True)
    d.text(195, 12, "4 Ω", BLUE)
    d.line("M310 66" + " a7.5 7.5 0 0 1 0 15"*4, MAGENTA, 2.6)
    d.text(336, 96, "L", BLUE, 19)
    d.circle(79, 89, 23, BLUE, "none")
    d.wave(64, 94, 89, 8, 1, BLUE, -pi/2)
    d.circle(193, 159, 23, BLUE, "none")
    d.text(193, 159, "A", BLUE, 19)
    d.text(193, 118, "2 A RMS", BLUE)
    d.save()


def tones():
    d = Drawing(7, 198, "Two output tones shown separately on the same time scale. The 2 Hz cosine traces two cycles from zero to one second and the 3 Hz cosine traces three.")
    for baseline, freq, color in ((47, 2, BLUE), (131, 3, MAGENTA)):
        d.arrow(77, baseline+34, 77, baseline-42, INK, 1.4)
        d.text(38, baseline-27, "Output", INK, 16)
        d.text(38, baseline, f"{freq} Hz", color)
        d.arrow(73, baseline, 350, baseline, INK, 1.4)
        d.text(376, baseline, "t (s)", INK, 16)
        d.wave(77, 336, baseline, 27, freq, color)
    d.line("M336 11 V166", GRAY, 1.3, "4 4")
    for x, label in ((77, "0"), (336, "1")):
        d.text(x, 179, label)
    d.save()


def filtering():
    d = Drawing(8, 186, "The input combines 2 V DC and a cosine of 2 V peak amplitude. The filter gain is one for DC and one half for the cosine.")
    d.line("M36 50 H150", BLUE, 2.6)
    d.text(93, 27, "2 V DC", BLUE)
    d.line("M36 137 H150", GRAY, 1.3)
    d.wave(36, 150, 137, 22, 2, MAGENTA)
    d.text(93, 101, "2 V peak", MAGENTA)
    d.line("M154 50 H194 M154 137 H194")
    d.arrow(194, 50, 194, 73)
    d.arrow(194, 137, 194, 113)
    d.circle(194, 93, 19, INK, "none")
    d.text(194, 93, "+", INK, 24)
    d.arrow(213, 93, 241, 93)
    d.box(242, 42, 112, 102, color=INK)
    d.text(298, 64, "Gain")
    d.text(298, 92, "DC × 1", BLUE, 16)
    d.text(298, 119, "Cosine × ½", MAGENTA, 16)
    d.arrow(354, 93, 389, 93)
    d.save()


def bandwidth():
    d = Drawing(9, 186, "A single power-spectrum peak crosses the half-power line at 2 kHz and 6 kHz. Dashed guides project those crossings onto the frequency axis.")
    d.arrow(61, 147, 374, 147, INK, 1.5)
    d.arrow(61, 147, 61, 12, INK, 1.5)
    d.text(78, 17, "Power", INK, 15, "start")
    d.line("M61 92 H364", GRAY, 1.4, "4 5")
    d.line("M61 37 H209", GRAY, 1.4, "4 5")
    d.text(50, 37, "P", INK, 16, "end")
    d.text(50, 92, "P/2", INK, 16, "end")
    d.line("M61 147 L209 37 L357 147", BLUE, 3)
    for x, label in ((135, "2"), (283, "6")):
        d.line(f"M{x} 92 V147", MAGENTA, 1.6, "4 4")
        d.circle(x, 92, 3.25, MAGENTA, MAGENTA)
        d.text(x, 164, label, MAGENTA, 17)
    d.text(355, 166, "f (kHz)", INK, 15)
    d.save()


def receiver():
    d = Drawing(10, 158, "The incoming station and a 900 kHz cosine feed a multiplier. Its output enters a filter tuned to 100 kHz.")
    d.text(65, 28, "Station", BLUE)
    d.arrow(19, 51, 129, 51)
    d.circle(150, 51, 20, MAGENTA, "none")
    d.line("M142 43 L158 59 M142 59 L158 43", MAGENTA, 2.8)
    d.arrow(150, 112, 150, 72)
    d.text(150, 132, "900 kHz cosine", BLUE)
    d.arrow(170, 51, 228, 51)
    d.box(230, 17, 105, 68)
    d.text(282, 39, "100 kHz", BLUE)
    d.text(282, 63, "filter", BLUE)
    d.arrow(335, 51, 381, 51)
    d.save()


def signed_area():
    d = Drawing(11, 228, "The signal is +1 between 0 and 1, then −2 between 1 and 2. The unit-height window below spans 0.5 to 1.5 on the same horizontal scale.")
    d.text(11, 14, "Signal", BLUE, 16, "start")
    d.text(11, 152, "Window", MAGENTA, 16, "start")
    for baseline in (57, 185):
        d.arrow(14, baseline, 387, baseline, INK, 1.4)
    d.line("M90 13 V126 M90 142 V191", INK, 1.4)
    for x in (150, 270):
        d.line(f"M{x} 12 V191", GRAY, 1.3, "3 4")
    d.line("M34 57 H90 V31 H210 V109 H330 V57 H370", BLUE, 2.8)
    d.line("M34 185 H150 V159 H270 V185 H370", MAGENTA, 2.8)
    d.text(68, 31, "+1", BLUE, 16)
    d.text(68, 109, "−2", BLUE, 16)
    d.text(110, 159, "1", MAGENTA, 16)
    for i, label in enumerate(["0", "0.5", "1", "1.5", "2"]):
        x = 90+i*60
        d.line(f"M{x} 185 v5", INK, 1.4)
        d.text(x, 206, label, INK, 16)
    for y in (77, 205):
        d.text(382, y, "τ", INK)
    d.save()


def modulated():
    d = Drawing(12, 156, "The input occupies the frequency interval from −1 kHz to +1 kHz. A multiplier combines this signal with a 5 kHz cosine.")
    d.text(100, 18, "Input band", BLUE)
    d.arrow(12, 61, 192, 61, INK, 1.5)
    d.line("M35 61 H165", BLUE, 6)
    for x, label in ((35, "−1"), (100, "0"), (165, "1")):
        d.line(f"M{x} 53 v16", INK, 1.5)
        d.text(x, 85, label, INK, 16)
    d.text(100, 110, "f (kHz)", INK, 16)
    d.text(226, 39, "Signal", BLUE, 16)
    d.arrow(204, 61, 270, 61)
    d.circle(291, 61, 20, MAGENTA, "none")
    d.line("M283 53 L299 69 M283 69 L299 53", MAGENTA, 2.8)
    d.arrow(291, 115, 291, 82)
    d.text(291, 135, "5 kHz cosine", BLUE)
    d.arrow(311, 61, 388, 61)
    d.save()


def poles():
    d = Drawing(13, 190, "The horizontal axis is the real part of s. Poles marked by crosses sit on it at −3 and +2. The vertical axis is the imaginary axis.")
    d.arrow(21, 91, 381, 91, INK, 1.6)
    d.arrow(220, 172, 220, 15, INK, 1.6)
    d.text(245, 18, "jω", BLUE, 18)
    d.text(376, 113, "σ", BLUE, 18)
    d.text(207, 115, "0", INK, 15)
    for x, label in ((82, "−3"), (312, "+2")):
        d.line(f"M{x-7} 84 l14 14 M{x-7} 98 l14 -14", MAGENTA, 3.5)
        d.text(x, 118, label, MAGENTA, 17)
    d.save()


def loop():
    d = Drawing(14, 163, "The reference enters a summing junction with positive sign. The plant is one over s plus two. The output returns through a gain of three to a selectable plus or minus input.")
    d.text(30, 19, "r", BLUE, 19)
    d.arrow(16, 45, 75, 45)
    d.circle(95, 45, 19, INK, "none")
    d.text(95, 45, "Σ", BLUE, 20)
    d.text(66, 22, "+", BLUE, 18)
    d.arrow(114, 45, 166, 45)
    d.text(140, 20, "e", BLUE, 18)
    d.box(167, 12, 94, 66, color=BLUE)
    d.text(214, 29, "1", BLUE, 17)
    d.line("M184 45 H244", BLUE, 1.5)
    d.text(214, 62, "s + 2", BLUE, 17)
    d.arrow(261, 45, 382, 45)
    d.text(360, 19, "y", BLUE, 19)
    d.circle(326, 45, 2.6)
    d.line("M326 45 V127 H259")
    d.arrow(259, 127, 244, 127)
    d.box(185, 105, 58, 44, "3")
    d.line("M185 127 H95")
    d.arrow(95, 127, 95, 65)
    d.text(72, 82, "±", MAGENTA, 21)
    d.save()


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    for figure in (battery, parallel, sensor, discharge, quarter_cycle, rms, tones,
                   filtering, bandwidth, receiver, signed_area, modulated, poles, loop):
        figure()


if __name__ == "__main__":
    main()
