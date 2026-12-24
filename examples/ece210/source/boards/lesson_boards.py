"""Still teaching diagrams. Each named word in a cue adds one step to a figure.

The diagram holds its geometry across cuts. The formula and captions are
composed separately so a new line of text need not change the picture.
"""
from math import atan2, cos, exp, log, pi, sin, sqrt

from circuit_boards import Board, AMBER, BLUE, GRID, INK, RED, TEAL, WHITE

GREY = "#5d6977"
SKY = "#d9edfb"
MINT = "#d4eee8"
ROSE = "#fbdeda"
DIAGRAMS = {}


def diagram(fn):
    DIAGRAMS[fn.__name__] = fn
    return fn


def draw(pen, cue, progress):
    name, start = cue["art"].split(".")
    count = len(cue.get("diagram_words", cue.get("cuts", [])))
    step = int(start) + round(progress * count)
    DIAGRAMS[name](Board(pen, step, progress), step)


def points(fn, left, right, n=240):
    return [fn(left + (right-left)*i/n) for i in range(n+1)]


class Graph:
    """Simple linear axes. The same coordinate map draws curves and areas."""
    def __init__(self, b, x, y, box=(103, 68, 859, 392)):
        self.b, self.x, self.y = b, x, y
        self.left, self.top, self.right, self.bottom = box

    def __call__(self, x, y):
        u = (x-self.x[0])/(self.x[1]-self.x[0])
        v = (y-self.y[0])/(self.y[1]-self.y[0])
        return (self.left+u*(self.right-self.left), self.bottom+v*(self.top-self.bottom))

    def axes(self, xticks, yticks, xname, yname, *, xtop=False, side=False, size=24):
        """Name both axes. Use None for a one-dimensional number line."""
        b = self.b
        x0, y0 = self(0, 0)
        b.arrow((self.left-6, y0), (self.right+18, y0), INK, 3)
        b.text(self.right+27, y0, xname, INK, size, "lm")
        if yname is not None:
            b.arrow((x0, self.bottom+5), (x0, self.top-16), INK, 3)
            if side:
                b.text(self.left/2, (self.top+self.bottom)/2, yname, INK, size)
            else:
                b.text(x0, self.top-39, yname, INK, size)
        for value in xticks:
            x, label = value if isinstance(value, tuple) else (value, str(value).replace("-", "−"))
            a, z = self(x, 0)
            b.wire((a,z-6), (a,z+6), width=3)
            b.text(a if a!=x0 else a-14, z+(-24 if xtop and a!=x0 else 25), label, INK, size)
        for value in yticks:
            y, label = value if isinstance(value, tuple) else (value, str(value).replace("-", "−"))
            _, z = self(0, y)
            b.wire((x0-6,z), (x0+6,z), width=3)
            b.text(x0-14, z, label, INK, size, "rm")

    def line(self, *p, color=BLUE, width=5):
        self.b.wire(*[self(*xy) for xy in p], color=color, width=width)

    def dash(self, p, q, color=GREY):
        a, b = self(*p), self(*q)
        distance = max(abs(b[0]-a[0]), abs(b[1]-a[1]))
        n = max(1, round(distance/15))
        def at(t):
            return tuple(u+(v-u)*t/n for u, v in zip(a,b))
        for i in range(n):
            self.b.wire(at(i),at(i+.54), color=color, width=3)

    def trace(self, fn, color=BLUE, width=5, start=None, end=None):
        self.line(*points(lambda t:(t,fn(t)), self.x[0] if start is None else start,
                          self.x[1] if end is None else end, 360), color=color, width=width)

    def dot(self, x, y, color=BLUE):
        self.b.circle(*self(x,y), 7, color)

    def label(self, x, y, text, color=INK, size=26, anchor="mm"):
        self.b.text(*self(x,y),text,color,size,anchor)

    def area(self, *p, color=SKY):
        self.b.pen.polygon([self(*xy) for xy in p], fill=color)

    def shade(self, fn, lo, hi, color=SKY):
        self.area((lo,0), *points(lambda t:(t,fn(t)),lo,hi), (hi,0), color=color)


def block(b, x, y, width, height, name, color=BLUE, size=27):
    b.pen.rectangle((x-width/2, y-height/2, x+width/2, y+height/2),
                    fill=WHITE, outline=color, width=4)
    b.text(x, y, name, color, size)


def coil(b, x, top, bottom):
    y = (top+bottom)/2
    b.wire((x,top),(x,y-64))
    for i in range(4):
        b.pen.arc((x-16, y-64+i*32, x+16, y-32+i*32), -90, 90, fill=INK, width=5)
    b.wire((x,y+64),(x,bottom))


# Voltage, current and power
@diagram
def lamp(b,s):
    b.source(205,85,374)
    b.text(145,229,"Battery",INK,25,"rm")
    b.wire((205,85),(520,85),(520,374),(205,374))
    b.lamp(520,229,1)
    for y,label in [(85,"A"),(374,"B")]:
        b.circle(520,y)
        b.text(520,y+(-32 if y<200 else 34),label,INK,28)
    if s>=1:
        b.wire((520,85),(798,85),(798,229),color=RED)
        b.wire((520,374),(798,374),(798,229),color=GREY)
        b.circle(798,229,46,INK,WHITE)
        b.text(798,228,"V",BLUE,34)
    if s>=2:
        b.arrow((294,85),(438,85),BLUE)
        b.text(366,49,"i",BLUE,32)


@diagram
def loop(b,s):
    b.source(192,88,389)
    b.resistor((192,88),(714,88))
    b.resistor((714,88),(714,389))
    b.wire((714,389),(192,389))
    b.circle(714,88)
    if 1<=s<8:
        b.text(132,238,"12 V",INK,27,"rm")
    if 4<=s<8:
        b.text(453,45,"2 kΩ",INK,27)
    if 5<=s<8:
        b.text(760,238,"4 kΩ",INK,27,"lm")
    if s>=2:
        b.arrow((247,88),(346,88))
        b.text(298,49,"i₁",BLUE,29)
        b.arrow((714,103),(714,178))
        b.text(747,143,"i₂",BLUE,29)
    if s==8:
        return
    if s>=3:
        b.arrow((262,293),(262,179),TEAL)
        b.text(306,235,"+",TEAL,33)
    if s>=6:
        b.text(453,148,"4 V",RED,28)
        b.arrow((404,184),(502,184),RED)
    if s>=7:
        b.text(580,238,"8 V",RED,28)
        b.arrow((638,190),(638,286),RED)


@diagram
def plane(b,s):
    g=Graph(b,(-5.5,5.5),(-1,5.2),(150,67,810,439))
    g.axes((0,),(), "Real","Imaginary" if s else None)
    if s>=2:
        g.line((0,0),(3,0),color=TEAL,width=6)
        g.label(1.5,-.47,"3",TEAL)
    if s>=3:
        g.line((3,0),(3,4),color=TEAL,width=6)
        g.label(3.48,2,"4",TEAL)
    if s>=4:
        b.arrow(g(0,0),g(3,4),BLUE,6)
        g.label(3.28,4.34,"z",BLUE,29)
    if s>=5:
        x,y=g(0,0)
        b.pen.arc((x-90,y-90,x+90,y+90),-53,0,fill=AMBER,width=4)
        g.label(1.85,.83,"θ",AMBER,29)
    if s>=6:
        g.dash((-4,3),(-4,0)); g.dash((-4,3),(0,3))
        g.label(-4,-.48,"−4",RED)
        g.label(.43,3,"3",RED)
        b.arrow(g(0,0),g(-4,3),RED,6)
        g.label(-4.27,3.45,"jz",RED,29)


# Resistive networks
@diagram
def fork(b,s):
    b.source(160,100,366,True)
    for y in (100,366):
        b.wire((160,y),(795,y),color=BLUE if s and y==100 else INK)
        b.circle(465,y)
    for x in (465,795):
        b.resistor((x,100),(x,366))
        b.arrow((x,110),(x,173))
    if s:
        b.text(465,56,"v",BLUE,31)
        b.ground(465,366)


def diamond(b,x,y):
    b.wire((x,y-60),(x+42,y),(x,y+60),(x-42,y),(x,y-60))
    b.arrow((x,y-28),(x,y+28),TEAL,4)


def branches(b,s,controlled=False,values=True):
    b.source(156,99,374)
    b.resistor((156,99),(559,99))
    b.wire((559,99),(785,99))
    b.wire((156,374),(785,374))
    b.resistor((785,99),(785,374))
    b.circle(559,99)
    b.text(559,54,"v",BLUE,32)
    b.ground(559,374)
    if values and s>=(5 if controlled else 1):
        b.text(101,236,"9 V",INK,27,"rm")
    if values and s>=5:
        b.text(358,52,"3 kΩ",INK,27)
    if values and s>=(4 if controlled else 2):
        b.text(828,236,"3 kΩ",INK,27,"lm")
    if controlled:
        if s>=1:
            b.arrow((195,99),(274,99))
            b.text(234,57,"iₓ",BLUE,30)
        if s>=2:
            b.wire((559,99),(559,374))
            b.wire((559,174),(559,298),color=WHITE,width=7)
            b.wire((559,176),(601,236),(559,296),(517,236),(559,176))
            b.arrow((559,264),(559,208),TEAL,4)
            b.text(478,236,"2iₓ" if values and s>=3 else "iₛ",TEAL,28,"rm")
    elif s>=3:
        b.source(559,99,374,True)
        b.text(503,236,"1 mA",TEAL,27,"rm")
        if s>=4:
            b.arrow((189,99),(275,99))
            b.text(228,59,"1 mA" if s>=7 else "i",BLUE,27)
        if s>=6:
            b.arrow((785,108),(785,178))
            if s>=8:
                b.text(823,142,"2 mA",BLUE,27,"lm")


@diagram
def node(b,s):
    branches(b,s)


@diagram
def control(b,s):
    branches(b,s,True)


@diagram
def junction(b,s):
    branches(b,1+s,True,False)


@diagram
def terminal(b,s):
    equivalent(b,0)
    if s>=1:
        b.text(113,227,"Vₜₕ",BLUE,30,"rm")
    if s>=2:
        b.text(438,61,"Rₜₕ",BLUE,30)
    if s>=3:
        b.resistor((715,110),(715,345),TEAL)
        b.arrow((547,110),(647,110),TEAL)
        b.text(598,68,"i",TEAL,30)
        b.text(766,228,"v",TEAL,29)
        b.text(766,158,"+",TEAL,29)
        b.text(766,299,"−",TEAL,29)



# Equivalent sources and ideal amplifiers
@diagram
def port(b,s):
    block(b,298,227,278,264,"Sensor",INK,30)
    for y in (149,305):
        b.wire((436,y),(590,y))
        if s:
            b.wire((590,y),(760,y),(760,227),color=RED if y==149 else GREY)
        b.circle(590,y,8,INK,WHITE)
    if s:
        b.circle(760,227,46,INK,WHITE)
        b.text(760,225,"V",BLUE,34)


@diagram
def amp(b,s):
    block(b,134,124,166,82,"Sensor",TEAL)
    b.wire((216,124),(365,124))
    b.wire((365,43),(365,309),(603,176),(365,43))
    b.text(398,124,"+",INK,33)
    b.text(398,228,"−",INK,33)
    b.wire((603,176),(882,176))
    b.circle(882,176,7,INK,WHITE)
    b.circle(721,176)
    b.wire((365,228),(297,228),(297,349))
    if s==0:
        b.wire((297,349),(721,349),(721,176),color=BLUE)
    else:
        b.resistor((297,349),(721,349),BLUE)
        b.wire((721,349),(721,176),color=BLUE)
        b.resistor((90,349),(297,349),BLUE)
        b.ground(90,349)
        b.text(193,301,"R",BLUE,28)
        b.text(509,301,"R",BLUE,28)
        b.circle(297,349)
    if s>=2:
        b.text(277,85,"2 V",TEAL,30)
    if s==3:
        b.text(813,126,"4 V",BLUE,30)
    if s>=4:
        b.text(798,125,"3 V",RED,30)
        b.text(798,74,"Limit",RED,25)


@diagram
def test(b,s):
    # Set the independent voltage to zero first. Current arrows into both
    # branches refer to the direction in which the port absorbs test current.
    b.wire((183,84),(733,84))
    b.resistor((183,84),(183,258))
    if s<2:
        b.source(183,258,395)
    else:
        b.wire((183,258),(183,395),color=BLUE)
    b.wire((183,395),(733,395))
    if s>=1:
        b.text(131,171,"2 kΩ",INK,26,"rm")
        b.wire((485,84),(485,179))
        diamond(b,485,239)
        b.wire((485,299),(485,395))
        b.circle(485,84); b.circle(485,395)
        b.text(562,238,"iₓ",TEAL,28)
        b.arrow((239,119),(239,207),TEAL)
        b.text(289,160,"iₓ",TEAL,28)
    if s>=3:
        b.wire((733,84),(815,84))
        b.wire((733,395),(815,395))
        b.source(815,84,395)
        b.text(895,238,"2 V",BLUE,27)
    for y in (84,395):
        b.circle(733,y,7,INK,WHITE)
    if s>=4:
        b.text(277,261,"1 mA",TEAL,26)
    if s>=5:
        b.text(573,294,"1 mA",TEAL,26)
    if s>=6:
        b.arrow((694,84),(579,84),BLUE)
        b.text(635,41,"2 mA",BLUE,26)


def equivalent(b,s,left=161,right=715):
    b.source(left,110,345)
    b.resistor((left,110),(right,110))
    b.wire((left,345),(right,345))
    if s>=1:
        b.text(left-50,227,"6 V",INK,26,"rm")
    if s>=2:
        b.text((left+right)/2,66,"1 kΩ",INK,26)
    for y in (110,345):
        b.circle(right,y,7,INK,WHITE)


@diagram
def norton(b,s):
    if s<4:
        equivalent(b,s)
        if s>=3:
            b.wire((715,110),(715,345),color=TEAL)
            b.arrow((715,180),(715,265),TEAL)
            b.text(771,228,"Iₙ",TEAL,29)
    else:
        b.source(210,110,345,True)
        b.text(153,227,"6 mA",TEAL,26,"rm")
        for y in (110,345):
            b.wire((210,y),(715,y))
            b.circle(460,y); b.circle(715,y,7,INK,WHITE)
        b.resistor((460,110),(460,345))
        b.text(513,227,"1 kΩ",INK,26,"lm")


@diagram
def power(b,s):
    equivalent(b,2,124,390)
    b.resistor((390,110),(390,345),BLUE)
    b.text(433,227,"Rₗ",BLUE,28)
    if s>=1:
        g=Graph(b,(0,6),(0,10.8),(542,91,828,347))
        g.axes((0,1) if s>1 else (0,),(), "Rₗ (kΩ)", "Pₗ (mW)")
        g.trace(lambda x:36*x/(1+x)**2)
        g.dot(0,0)
        if s>=2:
            g.dash((1,0),(1,9),RED)
            g.dot(1,9,RED)
            g.label(2.1,9.9,"Peak",RED,25)


# Switching and stored energy
@diagram
def rc(b,s):
    if s<2 or s>4:
        b.source(165,88,351)
    else:
        b.wire((165,88),(165,351),color=BLUE)
    b.wire((165,88),(232,88))
    b.wire((232,88),(339,88 if s else 36))
    b.circle(232,88,7,INK,WHITE)
    b.circle(339,88,7,INK,WHITE)
    b.resistor((339,88),(626,88))
    b.wire((626,88),(822,88))
    b.wire((165,351),(822,351))
    b.ground(475,351)
    if s>=1:
        b.resistor((626,88),(626,351))
        b.circle(626,88); b.circle(626,351)
    if 2<=s<=4:
        for y in (88,351):
            b.circle(822,y,8,BLUE,WHITE)
    else:
        b.capacitor(822,219,88,351,.65 if s==0 else 0)
    if s>=3:
        b.text(483,43,"3 kΩ",INK,26)
    if s>=4:
        b.text(574,219,"6 kΩ",INK,26,"rm")
    if s>=5:
        b.text(822,407,"100 µF",TEAL,26)
    if s>=6:
        b.text(91,219,"9 V",INK,27)


@diagram
def rl(b,s):
    b.source(176,91,353)
    b.resistor((176,91),(712,91))
    coil(b,712,91,353)
    b.wire((712,353),(176,353))
    b.arrow((622,161),(622,281),BLUE)
    b.text(530,220,"Initial 1 A" if s else "i",BLUE,27)
    if s>=1:
        b.text(96,219,"6 V",INK,27)
    if s>=2:
        b.text(444,49,"2 Ω",INK,27)
    if s>=3:
        b.text(805,220,"1 H",INK,27)


@diagram
def switch(b,s):
    if s:
        rl(b,0)
    else:
        rc(b,0)


@diagram
def igap(b,s):
    g=Graph(b,(0,2.1),(0,3.5))
    g.axes((0,0.5,1,1.5,2),(1,2,3),"t (s)","i (A)")
    if s>=1:
        g.trace(lambda t:3*(1-exp(-2*t)),TEAL,4)
        if s<3:
            g.label(.95,1.93,"Zero state",TEAL)
    if s>=2:
        g.trace(lambda t:exp(-2*t),AMBER,4)
        g.label(.7,.61,"Zero input",AMBER)
    if s>=3:
        g.trace(lambda t:3-2*exp(-2*t),BLUE,6)
        g.label(.39,2.82,"Total",BLUE)
        g.dot(0,1)
        g.label(1.1,2.12,"Zero state",TEAL)



# Sinusoids, impedances, and frequency response
@diagram
def fall(b,s):
    g=Graph(b,(0,4.3),(0,4.45))
    g.axes((0,1,2,3,4) if s>=2 else (), (1,2,3,4) if s>=2 else (), "t (s)","Voltage (V)")
    if s>=1:
        g.trace(lambda t:4*exp(-t),TEAL)
        g.label(.57,3.31,"Source",TEAL)
    if s>=2:
        g.trace(lambda t:4*t*exp(-t),BLUE)
        g.label(2.58,1.49,"Capacitor",BLUE)
    if s>=3:
        g.dash((1,0),(1,4/exp(1)),RED)
        g.dot(1,4/exp(1),RED)


@diagram
def onewave(b,s):
    g=Graph(b,(0,2.2),(-1.28,1.28))
    g.axes((),(),"t (s)","v (V)")
    g.trace(lambda t:cos(2*pi*t))
    if s:
        g.trace(lambda t:.5*cos(6*pi*t),TEAL,4)


@diagram
def lag(b,s):
    if s>=4:
        g=Graph(b,(0,1.6),(-1.35,1.35))
        g.axes((),(),"t (s)","v (V)")
        g.trace(lambda t:cos(2*pi*t),GREY,4)
        g.trace(lambda t:cos(2*pi*t-pi/4)/sqrt(2))
        for x,y,color in ((1,1,GREY),(1.125,1/sqrt(2),BLUE)):
            g.dash((x,y),(x,1.32),color)
            g.dot(x,y,color)
        b.arrow(g(1,1.27),g(1.125,1.27),TEAL,4)
        g.label(.13,1.13,"Input",GREY)
        g.label(.38,.61,"Output",BLUE)
        return
    g=Graph(b,(-1.5,2.4),(-.85,1.35),(150,74,774,426))
    g.axes((),(),"Real","Imaginary")
    if s>=1:
        b.arrow(g(0,0),g(1,0),TEAL)
        g.label(.69,.19,"1",TEAL)
    if s>=2:
        b.arrow(g(1,0),g(1,1),TEAL)
        g.label(1.2,.48,"j",TEAL)
        b.arrow(g(0,0),g(1,1),TEAL,6)
        g.label(1.37,1.06,"1 + j",TEAL)
    if s>=3:
        b.arrow(g(0,0),g(.5,-.5),BLUE,6)
        g.label(.71,-.57,"V / F",BLUE,26,"lm")


@diagram
def series(b,s):
    b.source(144,98,395,True)
    if s>=6:
        b.resistor((144,98),(448,98))
        b.text(300,52,"4 Ω",INK,26)
    else:
        b.wire((144,98),(448,98))
    coil(b,448,98,266)
    b.capacitor(448,326,266,395,0)
    b.wire((144,395),(448,395))
    if s>=1:
        b.text(389,185,"10 mH",INK,26,"rm")
    if s>=4:
        b.text(367,326,"100 µF",INK,26,"rm")
    if s>=2:
        b.arrow((689,243),(876,243),GREY)
        b.text(883,206,"I",GREY,27)
    if s>=3:
        b.arrow((689,243),(689,70),BLUE,6)
        b.text(735,90,"Vₗ",BLUE,28)
    if s>=5:
        b.arrow((689,243),(689,416),RED,6)
        b.text(735,399,"V",RED,28)
        b.text(755,407,"C",RED,20)
    if s>=6:
        b.arrow((689,243),(758,243),TEAL,6)
        b.text(749,285,"Vᵣ",TEAL,28)


@diagram
def reactance(b,s):
    series(b,0)
    if s:
        b.text(388,187,"L",BLUE,31)
    if s>=2:
        b.text(364,329,"C",RED,31)
    if s>=3:
        b.arrow((690,242),(690,78),BLUE,6)
        b.text(733,93,"V",BLUE,29)
        b.text(750,102,"L",BLUE,20)
        b.arrow((690,242),(690,406),RED,6)
        b.text(733,391,"V",RED,29)
        b.text(750,400,"C",RED,20)


@diagram
def parallel(b,s):
    b.source(116,97,384)
    for y in (97,384):
        b.wire((116,y),(542,y))
        b.circle(325,y)
    coil(b,325,97,384)
    b.capacitor(542,240,97,384,0)
    if s>=1:
        b.arrow((753,240),(753,395),BLUE,6)
        b.text(804,375,"Iₗ",BLUE,29)
        b.arrow((290,101),(290,171),BLUE,4)
    if s>=2:
        b.arrow((753,240),(753,85),RED,6)
        b.text(804,105,"I",RED,29)
        b.text(818,113,"C",RED,20)
        b.arrow((578,101),(578,171),RED,4)
    if s>=3:
        b.circle(325,97,8,TEAL)
        b.text(219,52,"Iₛ = 0",TEAL,27)


@diagram
def match(b,s):
    b.source(175,105,380)
    b.wire((175,105),(716,105),(716,380),(175,380))
    block(b,446,105,180,81,"Source Z",INK)
    block(b,716,241,168,82,"Load Z",BLUE)
    b.arrow((573,105),(662,105),TEAL)
    b.text(616,63,"I",TEAL,29)


@diagram
def width(b,s):
    g=Graph(b,(0,2.35),(0,1.22),(105,85,674,367))
    def response(w,r=.42):
        return .42/sqrt(r*r+(w-1/w)**2) if w else 0
    g.axes((),(), "ω (rad/s)","I / Iₘₐₓ(R)")
    g.trace(response)
    if s>=1:
        g.dash((0,1/sqrt(2)),(2.25,1/sqrt(2)),RED)
        b.text(78, g(0,1/sqrt(2))[1],"0.707",RED,22,"rm")
        b.text(78,g(0,1)[1],"1",INK,22,"rm")
    if s>=2:
        for n,w in enumerate([sqrt(1+.21**2)-.21,sqrt(1+.21**2)+.21]):
            g.dash((w,0),(w,1/sqrt(2)))
            g.dot(w,1/sqrt(2),RED)
            g.label(w,-.13,["ω₁","ω₂"][n])
    if s==3:
        b.wire((766,274),(899,274),(899,141),(766,274),color=TEAL)
        b.text(829,306,"R",TEAL)
        b.text(928,209,"R",TEAL)
    if s>=4:
        g.trace(lambda w:response(w,.84),TEAL)
        for w in (sqrt(1+.42**2)-.42,sqrt(1+.42**2)+.42):
            g.dot(w,.5/sqrt(2),TEAL)
        g.line((sqrt(1+.42**2)-.42,.5/sqrt(2)),(sqrt(1+.42**2)+.42,.5/sqrt(2)),color=TEAL,width=3)
        g.label(1.43,.96,"R",BLUE)
        g.label(1.78,.46,"2R",TEAL)


@diagram
def tones(b,s):
    def slow(t):
        return 2*cos(2*t-pi/4)
    def fast(t):
        return .5*cos(6*t-pi/2)
    if s>=5:
        g=Graph(b,(0,6.45),(-3.1,3.1))
        g.axes((0,(pi,"π"),(2*pi,"2π")),(),"t (s)","y(t)")
        g.trace(lambda t:slow(t)+fast(t))
        return
    for j,(name,color) in enumerate([("2 rad/s",BLUE),("6 rad/s",TEAL)]):
        g=Graph(b,(0,6.45),(-4.2,4.2),(184,62+j*234,850,216+j*234))
        g.axes((),(),"t (s)","Amplitude")
        if s>j:
            b.text(95,139+j*234,name,color,25)
            g.trace(lambda t:(4 if j==0 else 2)*cos((2+4*j)*t),GREY if s>=3+j else color,4)
        if s>=3+j:
            g.trace(fast if j else slow,color,5)


@diagram
def drive(b,s):
    b.source(246,96,399)
    b.resistor((246,96),(712,96))
    coil(b,712,96,269)
    b.capacitor(712,327,269,399,0)
    b.wire((712,399),(246,399))
    b.arrow((313,96),(397,96),BLUE)
    b.text(357,55,"I",BLUE,28)


# Fourier series and isolated pulses
@diagram
def square(b,s):
    g=Graph(b,(-.23,6.83),(-1.39,1.39),(103,68,833,392))
    if s:
        g.area((0,0),(0,1),(pi,1),(pi,0))
    g.axes((),(-1,1),"θ (rad)" if s else "t (s)", "x(θ)" if s else "x(t)")
    if s:
        g.label(.11,-.25,"0",size=23)
        g.label(pi+.17,.26,"π",size=23)
        g.label(2*pi,.26,"2π",size=23)
    g.line((0,0),(0,1),(pi,1),(pi,-1),(2*pi,-1),(2*pi,0))
    if s>=2:
        g.trace(sin,RED,5,0,2*pi)


@diagram
def product(b,s):
    g=Graph(b,(0,6.8),(0,1.34),(103,68,833,392))
    g.shade(sin,0,pi)
    if s:
        g.shade(lambda x:-sin(x),pi,2*pi,MINT)
    g.axes((0,(pi,"π"),(2*pi,"2π")),(1,),"θ (rad)","x(θ) sin θ")
    g.trace(sin,BLUE,5,0,pi)
    if s:
        g.trace(lambda x:-sin(x),TEAL,5,pi,2*pi)


@diagram
def pair(b,s):
    g=Graph(b,(-1.6,1.6),(0,2.6),(103,68,802,392))
    ticks = [(0,"0")]
    if s>=2:
        ticks.append((1,"ω₀"))
    if s>=3:
        ticks.insert(0,(-1,"−ω₀"))
    g.axes(ticks, (2,) if s else (),"ω (rad/s)","Coefficient cₙ")
    for i,(n,color) in enumerate(((0,GREY),(1,BLUE),(-1,TEAL))):
        if s>i:
            g.line((n,0),(n,2),color=color,width=6)
            g.dot(n,2,color)


@diagram
def train(b,s):
    g=Graph(b,(-2.43,2.43),(0,1.29),(95,90,840,330))
    g.axes((),(),"t (s)","x(t)")
    for i in range(-2,3):
        if s<=1 or s==2 and i%2==0 or i==0:
            g.line((i-.14,0),(i-.14,1),(i+.14,1),(i+.14,0))
    if 0<s<3:
        g.label(0,-.23,"0")
        g.label(s,-.23,str(s))


@diagram
def pulse(b,s):
    g=Graph(b,(-2,2),(-.28,1.36))
    if s:
        g.shade(lambda t:cos(t*pi/2),0,1,MINT)
    g.axes((-1,1),(),"t (s)","x(t)")
    g.line((-1.91,0),(-1,0),(-1,1),(1,1),(1,0),(1.91,0))
    g.label(-1.17,1,"1",BLUE)
    if s:
        g.trace(lambda t:cos(t*pi/2),TEAL,5,-1,1)


@diagram
def sinc(b,s):
    g=Graph(b,(-3.25*pi,3.25*pi),(-.8,2.43),(103,68,802,392))
    g.axes((),(),"ω (rad/s)","X(ω)")
    g.trace(lambda t:2*sin(t)/t if abs(t)>.0001 else 2)
    if s>=1:
        g.dot(0,2)
        g.label(-.6,2.18,"2",BLUE)
    if s>=2:
        g.dot(pi,0,RED)
        g.label(pi-.15,-.27,"π",RED)


def trapezoid(b,s,height=False):
    g=Graph(b,(-5,5),(0,1.36),(111,81,813,359))
    a=4-sqrt(.6)
    if height:
        if s>=2:
            g.area((-a,0),(-a,(4-a)/2),(-2,1),(2,1),(a,(4-a)/2),(a,0))
    elif s in (1,2):
        g.area((-2,0),(-2,1),(2,1),(2,0))
        g.dash((-2,0),(-2,1))
        g.dash((2,0),(2,1))
        if s==2:
            for n in (-1,1):
                g.area((n*2,0),(n*2,1),(n*4,0),color=MINT)
    elif s>=3:
        for n in (-1,1):
            g.area((n*a,0),(n*a,(4-a)/2),(n*4,0),color=ROSE)
            g.line((n*a,0),(n*a,(4-a)/2),color=RED,width=3)
    g.axes((-4,-2,0,2,4) if s<4 or height else (-4,-2,0,2),(),"f (Hz)","|X(f)|²")
    g.line((-4,0),(-2,1),(2,1),(4,0))
    g.label(-2.23,1.08,"1",BLUE)
    if height:
        if s==1:
            g.dash((-4.3,.5),(4.3,.5),RED)
            for x in (-3,3):
                g.dot(x,.5,RED)
    elif s>=4:
        g.line((a,-.09),(4,-.09),color=RED,width=3)
        g.label((4+a)/2,-.22,"d",RED)
        if s>=5:
            g.dot(a,0,TEAL)
            g.label(a-.17,.59,"B",TEAL)
        if s>=6:
            b.arrow(g(0,-.34),g(a,-.34),TEAL,4)
            b.arrow(g(0,-.34),g(-a,-.34),TEAL,4)
            g.label(0,-.46,"2B",TEAL,23)


@diagram
def tails(b,s):
    trapezoid(b,s)


@diagram
def bands(b,s):
    trapezoid(b,s,True)


# Mixing and filtering
def spectrum(g,center,radius,height,color,fill):
    shape=[(center-radius,0),(center-.4*radius,height*.52),(center,height),
           (center+.4*radius,height*.52),(center+radius,0)]
    g.area(*shape,color=fill)
    g.line(*shape,color=color)


@diagram
def radio(b,s):
    g=Graph(b,(0,10),(0,1.4),(98,97,844,380))
    g.axes((),(),"f (Hz)","Magnitude")
    centers=[3,7] if s else [1.72,1.72]
    for x,h,col,fill in zip(centers,[1,.76],[BLUE,TEAL],[SKY,MINT]):
        spectrum(g,x,1.55,h,col,fill)
    g.label(centers[0],1.17,"Station A",BLUE)
    if s:
        g.label(7,.93,"Station B",TEAL)
    else:
        g.label(3.12,.84,"Station B",TEAL,26,"lm")


@diagram
def mix(b,s):
    b.text(126,91,"Message")
    b.arrow((206,91),(274,91))
    for x in ([305,597] if s else [305]):
        b.circle(x,91,30,INK,WHITE)
        b.text(x,89,"×",BLUE,36)
        b.arrow((x,197),(x,120),TEAL,4)
        b.text(x,223,"Carrier",TEAL)
    b.arrow((335,91),(567,91))
    b.text(453,49,"m(t)",INK,26)
    if s>=1:
        b.arrow((627,91),(722,91))
    if s>=5:
        block(b,809,91,174,76,"Low pass",TEAL)
    if s>=2:
        g=Graph(b,(-25,25),(0,1.1),(102,253,836,394))
        if s==3 or s==4:
            for center in (-20,20):
                spectrum(g,center,2,.45,TEAL,MINT)
        spectrum(g,0,2,.9,BLUE,SKY)
        ticks=() if s<4 else ((0,"0"),(18,"18"))
        g.axes(ticks,(),"f (kHz)","Magnitude")
        if s==4:
            g.dot(18,0,RED)
            g.dash((18,0),(18,.68),RED)


@diagram
def delay(b,s):
    g=Graph(b,(0,6.2),(0,1.3))
    g.axes((),(),"t (s)","Amplitude")
    for i in range(1+s):
        x=1.5+3*i
        col=BLUE if i else GREY
        g.line((x-1,0),(x-.42,1),(x+.13,.42),(x+.56,.42),(x+1,0),color=col)
        g.label(x,1.17,"Output" if i else "Input",col)
    if s:
        for x in (1.08,4.08):
            g.dash((x,0),(x,-.18))
        b.arrow(g(1.08,-.18),g(4.08,-.18),TEAL,4)
        g.label(2.55,-.23,"d",TEAL)


@diagram
def phase(b,s):
    g=Graph(b,(0,2460),(-4.95,0),(144,89,796,428))
    g.axes((0,2000) if s>=2 else (0,),(-4,) if s>=2 else (), "ω (rad/s)","Phase (rad)",xtop=True)
    if s:
        g.trace(lambda w:-.002*w,BLUE)
    if s>=2:
        g.dash((2000,0),(2000,-4),RED)
        g.dash((0,-4),(2000,-4),RED)
        g.dot(2000,-4,RED)



# Convolution, impulses, and sampling
@diagram
def echo(b,s):
    g=Graph(b,(-.55,5.1),(-.1,1.36))
    g.axes((0,),(),"t (s)","Amplitude")
    g.line((-.55,0),(0,0),(0,1),(1,1),(1,0),(5.1,0), color=GREY)
    g.label(.52,1.16,"Input",GREY)
    if s:
        g.trace(lambda x:(1-exp(-1))*exp(1-x) if x>1 else 1-exp(-x),BLUE,start=0)
        g.label(2.16,.54,"Output",BLUE)


@diagram
def over(b,s):
    g=Graph(b,(-1.15,3.21),(-1.85,1.85),(101,63,854,431))
    if s:
        t=[0,0,.63,1.54,2.42][s]
        lo=t-1
        for edge in (lo,t):
            g.dash((edge,-1.22),(edge,1.3),TEAL)
        if t>0 and lo<1:
            l,r=max(lo,0),min(t,1)
            g.area((l,0),(l,1),(r,1),(r,0))
        if t>1:
            l,r=max(lo,1),min(t,2)
            g.area((l,0),(l,-1),(r,-1),(r,0),color=ROSE)
        g.line((lo,1.3),(t,1.3),color=TEAL,width=4)
        g.label(lo,1.58,"t − 1",TEAL)
        g.label(t,1.58,"t",TEAL)
    g.axes((),(),"τ (s)","x(τ)")
    for x,dy in ((0,-.31),(1,-.31),(2,.31)):
        g.label(x-.1 if x!=2 else x+.1,dy,str(x),size=23)
    g.line((-1.05,0),(0,0),(0,1),(1,1),(1,0))
    g.line((1,0),(1,-1),(2,-1),(2,0),(3,0),color=RED)
    g.label(-.26,1,"+1",BLUE)
    g.label(.75,-1,"−1",RED)


@diagram
def conv(b,s):
    g=Graph(b,(-.25,3.45),(-1.35,1.35))
    g.axes((0,1,2,3),(-1,1),"t (s)","y(t)")
    knots=[(0,0),(1,1),(2,-1),(3,0)]
    for i in range(s):
        g.line(*knots[i:i+2])
        g.dot(*knots[i+1])


@diagram
def stepint(b,s):
    g=Graph(b,(-.52,3.42),(-.1,2.83))
    if s:
        t=[0,.73,1,2.66][s]
        g.dash((t,0),(t,2.38),TEAL)
        b.arrow(g(t,2.38),g(-.42,2.38),TEAL,4)
        g.label(t+.12,2.56,"t",TEAL)
        if s>=2:
            g.area((0,0),(1,2),(1,0))
        if s>=3:
            g.area((1,0),(1,2),(2,0),color=MINT)
    g.axes((0,1,2),(2,),"τ (s)","x(τ)")
    g.line((0,0),(1,2),(2,0))


@diagram
def sampling(b,s):
    g=Graph(b,(0,10.1),(-1.38,1.38))
    g.axes((),(),"t (s)","x(t)")
    g.trace(lambda x:cos(2*pi*.2*x),TEAL,4)
    if s>=2:
        g.trace(lambda x:cos(2*pi*.8*x),RED,4)
    if s>=1:
        for t in range(11):
            g.dot(t,cos(2*pi*.2*t))


def ramp_input(g):
    g.line((0,0),(3,3),(3,0),color=BLUE)


@diagram
def imp(b,s):
    g=Graph(b,(-.6,4.1),(0,3.74))
    g.axes((0,1,2,3),(1,2,3),"t","x(t)" if s<2 else "Impulse weight")
    if s<2:
        ramp_input(g)
    if s==1:
        b.arrow(g(2,0),g(2,1),TEAL,6)
        g.label(2.14,1,"Weight 1",TEAL,23,"lm")
    if s>=2:
        b.arrow(g(2,0),g(2,2),TEAL,6)
        g.label(2.23,2,"2",TEAL)


@diagram
def push(b,s):
    g=Graph(b,(-.41,5.63),(0,3.72))
    g.axes((0,1,2,3,4,5),(1,2,3),"t","Amplitude" if s else "x(t)")
    g.line((0,0),(3,3),(3,0),color=GREY)
    if s:
        g.line((2,0),(5,3),(5,0),color=TEAL)
        b.arrow(g(1.12,1.12),g(3.12,1.12),TEAL,4)
    else:
        b.arrow(g(2,0),g(2,1),TEAL,6)
        g.label(2.13,1,"Weight 1",TEAL,21,"lm")


@diagram
def shift(b,s):
    push(b,1)


@diagram
def jumps(b,s):
    top=Graph(b,(-1,3.42),(-.13,2.54),(116,59,837,210))
    top.axes((2,),(2,),"t","s(t)")
    top.line((-1,0),(0,0),(0,2),(2,0),(3.38,0))
    if s:
        g=Graph(b,(-1,3.42),(-1.33,2.28),(116,268,837,452))
        g.area((0,0),(0,-1),(2,-1),(2,0),color=ROSE)
        g.axes((),(-1,),"t","h(t)")
        g.line((0,0),(0,-1),(2,-1),(2,0),color=RED)
        if s>=2:
            b.arrow(g(0,0),g(0,2),TEAL,6)
            g.label(.18,2,"2",TEAL)


# Transform convergence and feedback
@diagram
def grow(b,s):
    g=Graph(b,(0,3.9),(0,4.6))
    g.axes((0,),(),"t","Amplitude" if s else "h(t)")
    g.trace(lambda t:exp(.36*t),RED)
    if s:
        g.trace(lambda t:exp(-.65*t),BLUE)
        g.label(2,.94,"Weighted",BLUE)
        g.label(2,2.67,"Original",RED)


@diagram
def delstep(b,s):
    g=Graph(b,(-.56,6.15),(-.2,1.5))
    g.axes((0,2),(1,),"t","Amplitude" if s else "x(t)")
    g.line((0,0),(2,0),(2,1),(6.14,1),color=GREY)
    if s:
        g.trace(lambda t:exp(-.38*t),TEAL,5,2)
        g.label(4.19,.46,"Weighted",TEAL)


@diagram
def stable(b,s):
    g=Graph(b,(-.47,3.6),(-.1,1.2))
    if s:
        g.shade(lambda t:exp(-2*t),0,3.6,MINT)
    g.axes((0,1,2,3),(1,),"t","h(t)")
    g.line((-.45,0),(0,0),(0,1))
    g.trace(lambda t:exp(-2*t),start=0)


def pole(g,x):
    u,v=g(x,0)
    g.b.wire((u-10,v-10),(u+10,v+10),color=RED,width=5)
    g.b.wire((u-10,v+10),(u+10,v-10),color=RED,width=5)


@diagram
def roc(b,s):
    g=Graph(b,(-4,2.45),(-1.9,1.9))
    if s>=1:
        g.area((-2,-1.9),(-2,1.9),(2.45,1.9),(2.45,-1.9),color=MINT)
        g.dash((-2,-1.9),(-2,1.9),TEAL)
    g.axes((0,),(),"σ","jω")
    pole(g,-2)
    g.label(-2.6,-.41,"Pole",RED)
    if s>=2:
        g.line((0,-1.9),(0,1.9),color=BLUE,width=6)


@diagram
def charge(b,s):
    if s>=3:
        g=Graph(b,(0,2.55),(0,10.1))
        g.axes((0,.5,1,1.5,2),(3,9),"t (s)","v (V)")
        g.dash((0,9),(2.45,9))
        g.trace(lambda t:9-6*exp(-2*t))
        g.dot(0,3)
        return
    b.source(197,118,368)
    b.wire((197,118),(282,118))
    b.wire((282,118),(402,118 if s else 56))
    b.circle(282,118,6,INK,WHITE)
    b.circle(402,118,6,INK,WHITE)
    b.resistor((402,118),(734,118))
    b.capacitor(734,244,118,368,.58)
    b.wire((734,368),(197,368))
    if s>=1:
        b.text(105,243,"9 V",INK,27)
    if s>=2:
        b.text(602,245,"Initial 3 V",TEAL,26,"rm")


@diagram
def repeat(b,s):
    if s>=2:
        g=Graph(b,(0,3.25),(0,2.3))
        g.axes((0,1,2,3),(1,2),"t","Terms of y(t)")
        g.trace(lambda t:2*exp(-2*t),BLUE)
        if s>=3:
            g.trace(lambda t:t*exp(-2*t),RED)
            g.label(1.2,.78,"Exponential",BLUE)
            g.label(2.2,.35,"Repeated pole term",RED,24)
    else:
        g=Graph(b,(-4,1.7),(-1.62,1.62))
        g.axes((-2,0),(),"σ","jω")
        if s:
            pole(g,-2)
            g.label(-2,.39,"Double pole",RED)


@diagram
def feedback(b,s):
    b.text(101,161,"R",INK,32)
    b.arrow((129,161),(273,161))
    b.circle(309,161,35,INK,WHITE)
    b.text(251,124,"+",INK,33)
    b.text(269,220,"−",INK,33)
    b.arrow((345,161),(503,161))
    b.text(422,116,"E",BLUE,30)
    block(b,584,161,156,100,"G",BLUE,34)
    b.arrow((662,161),(856,161))
    b.text(888,161,"Y",INK,31)
    b.circle(751,161)
    b.wire((751,161),(751,352),(309,352))
    b.arrow((309,352),(309,197),TEAL,4)



# Worked examples
@diagram
def batteries(b,s):
    for x in (203,730):
        b.source(x,90,361)
    b.resistor((203,90),(730,90))
    b.wire((203,361),(730,361))
    if s>=1:
        b.text(122,225,"12 V",INK,27)
    if s>=2:
        b.text(811,225,"4 V",INK,27)
    if s>=3:
        b.arrow((262,90),(362,90),BLUE)
        b.text(311,51,"i",BLUE)
    if s>=4:
        b.text(466,51,"4 Ω",INK,27)
    if s>=5:
        b.arrow((263,271),(263,169),TEAL)
        b.text(357,221,"Source",TEAL)
    if s>=6:
        b.arrow((675,169),(675,271),BLUE)
        b.text(576,221,"Battery",BLUE)
    if s>=7:
        b.text(469,143,"Resistor",AMBER)


@diagram
def meshes(b,s):
    for x in (150,809):
        b.source(x,94,397)
    for p,q in [(150,480),(480,809)]:
        b.resistor((p,94),(q,94))
        b.wire((p,397),(q,397))
    b.resistor((480,94),(480,397))
    for y in (94,397):
        b.circle(480,y)
    if s>=1:
        b.text(70,246,"12 V")
    if s>=2:
        b.text(888,246,"9 V")
    if s>=3:
        for x in (315,645):
            b.text(x,48,"2 Ω")
        b.text(422,246,"2 Ω")
    if s<=6:
        for i,(x,label,color) in enumerate([(300,"I₁",BLUE),(658,"I₂",TEAL)]):
            if s<i+4:
                continue
            path=points(lambda a:(x+70*cos(a),246+70*sin(a)),pi*.9,2.57*pi,75)
            b.wire(*path,color=color,width=4)
            b.arrow(path[-3],path[-1],color,4)
            b.text(x,246,label,color,29)
    if s>=6:
        b.arrow((521,183),(521,303),AMBER)
        b.text(547,245,"i",AMBER,27)
    if s>=7:
        b.text(480,48,"7 V",TEAL,28)
    if s>=8:
        b.arrow((193,94),(261,94),BLUE)
        b.text(277,152,"2.5 A",BLUE)
    if s>=9:
        b.arrow((759,94),(694,94),BLUE)
        b.text(684,152,"1 A",BLUE)


@diagram
def invert(b,s):
    b.source(139,177,396)
    b.ground(139,396)
    b.resistor((139,177),(411,177))
    b.wire((411,177),(567,177))
    b.wire((567,116),(567,360),(782,238),(567,116))
    b.text(601,177,"−",INK,31)
    b.text(601,299,"+",INK,31)
    b.wire((567,299),(477,299),(477,348))
    b.ground(477,348)
    b.wire((782,238),(903,238))
    b.circle(837,238)
    b.wire((411,177),(411,67))
    b.resistor((411,67),(837,67))
    b.wire((837,67),(837,238))
    b.circle(411,177)
    if s>=1:
        b.text(64,286,"1.2 V",TEAL)
    if s>=2:
        b.text(273,219,"2 kΩ")
    if s>=3:
        b.text(624,24,"6 kΩ")
    if s>=4:
        b.text(411,216,"0 V",BLUE,27)
    if s>=5:
        b.arrow((204,134),(340,134),BLUE)
        b.text(272,88,"i",BLUE,29)
    if s>=6:
        b.arrow((689,67),(777,67),TEAL)
        b.text(732,28,"i",TEAL,29)
    if s>=7:
        b.text(845,299,"−3.6 V",TEAL,27)


@diagram
def threshold(b,s):
    if s==6:
        b.wire((152,111),(152,367),color=BLUE)
    else:
        b.source(152,111,367)
    b.resistor((152,111),(517,111))
    b.wire((517,111),(794,111))
    b.wire((152,367),(794,367))
    b.ground(517,367)
    if s>=4:
        b.resistor((517,111),(517,367))
        b.text(448,239,"6 kΩ")
        b.circle(517,111)
    if s==6:
        for y in (111,367):
            b.circle(794,y,7,TEAL,WHITE)
    else:
        b.capacitor(794,239,111,367,.36)
        if s>=1:
            b.text(794,60,"Initial 1 V",TEAL,27)
        if s>=5:
            b.text(675,239,"50 µF")
    if 2<=s<6:
        b.text(82,239,"9 V")
    if s>=3:
        b.text(334,60,"3 kΩ")


@diagram
def thresholdplot(b,s):
    g=Graph(b,(0,.26),(0,6.7),(143,69,841,378))
    # First compare the endpoints. The curve, target, crossing time and
    # one-time-constant check have different cues.
    ticks = (0,(.1,"0.1"),(.2,"0.2")) if s < 5 else (0,(.1,"100"),(.2,"200"))
    g.axes(ticks,(1,6) if s<3 else (1,4,6),"t (s)" if s<5 else "t (ms)","v (V)")
    g.dash((0,6),(.26,6))
    g.dot(0,1)
    if s==1:
        b.arrow(g(.043,1),g(.043,5.97),TEAL,4)
        g.dash((0,1),(.043,1))
        g.label(.062,3.45,"5 V",TEAL)
    if s>=2:
        g.trace(lambda t:6-5*exp(-10*t))
    if s>=3:
        t=.1*log(2.5)
        g.dash((0,4),(t,4),RED)
        g.dot(t,4,RED)
        if s>=4:
            g.dash((t,0),(t,4),RED)
            g.label(t-.033,.59,"92 ms" if s>=5 else "0.092 s",RED)
        if s>=5:
            g.dash((.1,0),(.1,6-5/exp(1)),TEAL)
            g.dot(.1,6-5/exp(1),TEAL)


@diagram
def decay(b,s):
    b.source(240,103,347)
    b.resistor((240,103),(701,103))
    b.capacitor(701,225,103,347,.55)
    b.wire((701,347),(240,347))
    if s:
        b.text(584,225,"Initial 2 V",TEAL)
    if s>=2:
        b.text(468,56,"τ = 0.25 s")
    if s>=3:
        b.text(117,224,"6 exp(−t) V",BLUE)


@diagram
def decaygraph(b,s):
    g=Graph(b,(0,3.6),(0,6.55))
    g.axes((0,1,2,3),(2,4,6),"t (s)","Voltage (V)")
    if s:
        g.trace(lambda t:8*exp(-t)-6*exp(-4*t))
        g.label(1.4,3.33,"Capacitor",BLUE)
    if s>=2:
        g.trace(lambda t:6*exp(-t),TEAL)
        g.label(.61,5.43,"Source",TEAL)


@diagram
def tank(b,s):
    b.source(165,107,371)
    b.resistor((165,107),(540,107))
    b.wire((165,371),(540,371))
    if s<5:
        for y in (107,371):
            b.wire((540,y),(808,y))
            b.circle(540,y)
        coil(b,540,107,371)
        b.capacitor(808,239,107,371,0)
        if s>=3:
            b.text(710,238,"⅛ F")
        if s>=4:
            b.text(481,238,"1 H")
    else:
        b.wire((540,107),(540,371))
        block(b,540,239,134,90,"j4 Ω")
    if s:
        b.text(352,59,"3 Ω")
    if s>=2:
        b.text(80,221,"10 V",BLUE)
        b.text(80,258,"RMS",BLUE)
    if s>=6:
        b.arrow((206,107),(285,107),TEAL)
        b.text(246,153,"2 A",TEAL)


@diagram
def diffeq(b,s):
    block(b,480,217,227,128,"System",BLUE,29)
    b.arrow((195,217),(365,217))
    b.arrow((595,217),(789,217))
    b.text(131,217,"x(t)",BLUE,30)
    b.text(850,217,"y(t)",TEAL,30)
    if s:
        b.wire(*points(lambda x:(92+245*x,120-39*cos(3*pi*x)),0,1),color=BLUE,width=4)


@diagram
def triangle(b,s):
    g=Graph(b,(-.4,5.3),(0,5),(302,76,655,386))
    g.axes((0,),(),"Real","Imaginary")
    if s>=1:
        g.line((0,0),(3,0),color=TEAL,width=6)
        g.label(1.5,-.47,"3",TEAL)
    if s>=2:
        g.line((3,0),(3,4),color=TEAL,width=6)
        g.label(3.48,2,"4",TEAL)
    if s>=3:
        b.arrow(g(0,0),g(3,4),BLUE,6)
        g.label(1,2,"5",BLUE)
    if s>=4:
        x,y=g(0,0)
        b.pen.arc((x-90,y-90,x+90,y+90),-53,0,fill=AMBER,width=4)
        g.label(1.88,.79,"θ",AMBER,30)


@diagram
def waveout(b,s):
    g=Graph(b,(0,3.3),(-7.4,7.4))
    g.axes((),(),"t (s)","Amplitude")
    g.trace(lambda t:5*cos(4*t),GREY)
    g.label(.76,5.35,"Input",GREY)
    if s:
        g.trace(lambda t:6*cos(4*t-atan2(4,3)),BLUE)
        g.label(2.15,5.29,"Output",BLUE)


@diagram
def recttrain(b,s):
    g=Graph(b,(-3,3),(-.3,2.68))
    if s>=3:
        g.area((-.5,0),(-.5,2),(.5,2),(.5,0))
        for x in (-1,1):
            g.dash((x,0),(x,2.28))
    g.axes((-2,-1,0,1,2) if s>=2 else (), (),"t (s)","x(t) (V)")
    if s:
        g.label(-.24,2.26,"2",BLUE,24)
    for n in (-2,0,2):
        g.line((n-.5,0),(n-.5,2),(n+.5,2),(n+.5,0))
    if s>=4:
        g.trace(lambda t:2*cos(pi*t),RED,5,-.5,.5)


@diagram
def rectout(b,s):
    g=Graph(b,(-3,3),(-.68,2.67))
    g.axes((),(),"t (s)","Voltage (V)")
    for n in (-2,0,2):
        g.line((n-.5,0),(n-.5,2),(n+.5,2),(n+.5,0),color=GREY,width=3)
    if s:
        g.trace(lambda t:1+4/pi*cos(pi*t),BLUE)



@diagram
def trunc(b,s):
    g=Graph(b,(-.3,1.53),(-.12,1.22))
    if s>=2:
        g.shade(lambda t:exp(-2*t),0,1)
    g.axes((0,1),(1,),"t (s)","x(t)")
    g.line((-.28,0),(0,0),(0,1))
    g.trace(lambda t:exp(-2*t),BLUE,5,0,1)
    g.line((1,exp(-2)),(1,0),(1.48,0))
    if s>=1:
        g.dot(1,exp(-2),RED)


@diagram
def sync(b,s):
    b.text(93,196,"x(t)",INK,30)
    b.arrow((151,196),(242,196))
    for x in (282,585):
        if x==585 and s<2:
            break
        b.circle(x,196,40,INK,WHITE)
        b.text(x,193,"×",INK,40)
        if s:
            b.arrow((x,317),(x,237),TEAL,4)
            b.text(x,362,"Carrier" if x==282 else "Oscillator",TEAL)
    if s>=1:
        b.arrow((322,196),(545,196))
        b.text(430,150,"m(t)",BLUE,29)
    if s>=2:
        b.arrow((625,196),(724,196))
        b.text(585,402,"φ" if s<4 else "90°" if s<6 else "180°",TEAL,29)
    if s>=3:
        block(b,818,196,180,96,"Low pass",BLUE)
    if s in (5,7):
        b.text(818,100,"0" if s==5 else "−x(t)",BLUE,31)


@diagram
def left(b,s):
    if s<=2:
        for i,name in enumerate(("x(t)","h(t)")):
            g=Graph(b,(-3,2),(-.2,1.32),(142,66+220*i,829,203+220*i))
            g.axes((0,1) if not i else (0,),(),"t",name)
            if s and not i:
                g.line((-3,1),(1,1),(1,0))
            if s>=2 and i:
                g.trace(exp,TEAL,5,-3,0)
                g.line((0,0),(0,1),color=TEAL)
        return
    g=Graph(b,(-3,3),(-.37,1.48))
    t=-.72
    curve=lambda tau:exp(t-tau)
    if s>=4:
        g.shade(curve,t,1,MINT)
    g.axes(((t,"t"),0,1),(),"τ","Amplitude")
    g.line((-3,1),(1,1),(1,0))
    g.label(-2.16,1.18,"x(τ)",BLUE)
    g.trace(curve,TEAL,5,t,3)
    g.line((t,0),(t,1),color=TEAL)
    g.label(.5,.66,"h(t − τ)",TEAL)


@diagram
def leftout(b,s):
    g=Graph(b,(-4,2.36),(-.15,1.31))
    g.axes((0,1),(1,),"t","y(t)")
    g.trace(lambda t:1-exp(t-1),BLUE,5,-4,1)
    g.line((1,0),(2.33,0))
    g.dot(1,0)


@diagram
def identify(b,s):
    for i in range(2):
        g=Graph(b,(-.22,6.1),((-1.31,1.25) if s>=4 and i==0 else (-.23,1.3)),
                (104,51+227*i,853,197+227*i))
        if i==0 and s<3:
            name,xt="x(t)",(0,1)
        elif i==0 and s==3:
            name,xt="s(t)",(0,2,4)
        elif i==0:
            name,xt="h(t)",(0,2,4)
        else:
            name,xt="y(t)",(0,3,5)
        g.axes(xt,(),"t",name,side=True)
        if not i:
            if s in (1,2):
                g.line((0,0),(1,0),(1,1),(6,1))
                g.label(.72,1,"1",BLUE)
            elif s==3:
                g.line((2,0),(2,1),(4,1),(4,0),color=TEAL)
                g.label(1.73,1,"2",TEAL)
            elif s>=4:
                b.arrow(g(2,0),g(2,1),TEAL)
                g.label(2.23,1,"2",TEAL)
                if s>=5:
                    b.arrow(g(4,0),g(4,-1),RED)
                    g.label(4.35,-1,"−2",RED)
                    b.pen.rectangle((*g(3.84,-.12),*g(4.16,-.72)), fill=WHITE)
                    b.arrow(g(4,0),g(4,-1),RED)
                    g.label(3.77,.39,"4",INK,23)
        elif s>=2:
            g.line((3,0),(3,1),(5,1),(5,0),color=GREY)
            g.label(2.73,1,"2",GREY)
            if s>=6:
                g.line((3,0),(3,1),(5,1),color=TEAL)
                g.dot(3,1,TEAL)
            if s>=7:
                g.line((5,1),(5,0),color=RED)
                g.dot(5,1,RED)


@diagram
def strip(b,s):
    g=Graph(b,(-3.1,2.12),(-1.52,1.52))
    if s>=4:
        g.area((-2,-1.51),(-2,1.51),(1,1.51),(1,-1.51),color=MINT)
        for x in (-2,1):
            g.dash((x,-1.51),(x,1.51),TEAL)
    g.axes((0,),(),"σ","jω")
    for i,x in enumerate((-2,1)):
        if s>=i+1:
            pole(g,x)
            g.label(x+.18,-.33,"−2" if x<0 else "1",RED,25)
    if s>=3:
        g.line((0,-1.51),(0,1.51),color=BLUE,width=5)


@diagram
def twotails(b,s):
    g=Graph(b,(-4.1,4.1),(-.42,.13))
    g.axes((),(),"t","h(t)")
    g.label(-.47,-1/3,"−⅓",INK,22)
    if s>=1:
        g.trace(lambda t:-exp(-2*t)/3,BLUE,5,0,4)
    if s>=2:
        g.trace(lambda t:-exp(t)/3,TEAL,5,-4,0)


@diagram
def loopgain(b,s):
    b.text(101,161,"R",INK,32)
    b.arrow((129,161),(273,161))
    b.circle(309,161,35,INK,WHITE)
    b.text(251,124,"+",INK,33)
    b.arrow((345,161),(470,161))
    b.text(414,116,"E",BLUE,30)
    block(b,584,161,225,100,"3 / (s + 2)" if s else "Plant",BLUE,32)
    b.arrow((698,161),(856,161))
    b.text(888,161,"Y",INK,31)
    if s>=2:
        b.text(269,220,"−",INK,33)
        b.circle(751,161)
        b.wire((751,161),(751,352))
        b.arrow((751,352),(591,352),TEAL,4)
        block(b,531,352,120,88,"2",TEAL,32)
        b.wire((471,352),(309,352))
        b.arrow((309,352),(309,197),TEAL,4)


@diagram
def closed(b,s):
    g=Graph(b,(0,.75),(0,.46))
    g.axes((0,.25,.5),((.375,"⅜"),),"t (s)","y(t)")
    if s:
        g.dash((0,.375),(.75,.375))
        g.trace(lambda t:.375*(1-exp(-8*t)))



@diagram
def portmodel(b, s):
    """Keep the same terminal marks while the two source models are compared."""
    top, bottom = 105, 365
    b.source(100, top, bottom, True)
    b.resistor((283, top), (283, bottom))
    b.wire((100, top), (416, top))
    b.wire((100, bottom), (416, bottom))
    for y in (top, bottom):
        b.circle(283, y)
        b.circle(416, y, 8, INK, WHITE)
    b.text(409, 151, "+", RED, 32)
    b.text(409, 321, "−", INK, 32)
    if s >= 1:
        b.text(153, 235, "2 mA", BLUE, 26, "lm")
    if s >= 2:
        b.text(283, 43, "3 kΩ")
    if s >= 3:
        b.arrow((247, 147), (247, 190), TEAL)
    if 3 <= s <= 4:
        b.text(220, 162, "2 mA", TEAL, 24, "rm")
    if s >= 4:
        b.text(404, 235, "6 V" if s == 4 else ("3 V" if s >= 7 else "v"), RED, 29)
    if s >= 5:
        b.arrow((325, 80), (409, 80))
        b.text(369, 42, "1 mA", BLUE, 24)
    if s >= 6:
        b.text(220, 162, "1 mA", TEAL, 24, "rm")
    if s >= 8:
        b.source(622, top, bottom)
        b.resistor((622, top), (896, top))
        b.wire((622, bottom), (896, bottom))
        for y in (top, bottom):
            b.circle(896, y, 8, INK, WHITE)
        b.text(759, 44, "3 kΩ")
        b.text(686, 235, "6 V", BLUE, 27, "lm")
        b.text(897, 151, "+", RED, 32)
        b.text(897, 321, "−", INK, 32)
        b.text(895, 235, "3 V" if s >= 9 else "v", RED, 29)
        b.arrow((815, 80), (893, 80))
        b.text(854, 44, "1 mA" if s >= 9 else "i", BLUE, 24)


@diagram
def peaklocation(b, s):
    """Reactance curves cross where the series current reaches its maximum."""
    g = Graph(b, (0, 2.15), (0, 2.38), (152, 74, 802, 402))
    ticks = [(1, "1000" if s >= 4 else "ω₀")] if s >= 3 else []
    if s < 6:
        g.axes(ticks, [(1, "10")] if s >= 5 else [], "ω (rad/s)", "|X| (Ω)")
        if s >= 1:
            g.trace(lambda w: w, color=BLUE)
            g.label(1.77, 2.1, "Inductor", BLUE)
        if s >= 2:
            g.trace(lambda w: 1/w, color=TEAL, start=1/2.38)
            g.label(1.77, .83, "Capacitor", TEAL)
        if s >= 3:
            g.dash((1, 0), (1, 1))
            if s >= 5:
                g.dash((0, 1), (1, 1))
            g.dot(1, 1, RED)
    else:
        g.axes(ticks, [], "ω (rad/s)", "Current (A)")
        g.dash((1, 0), (1, 2))
        for ratio, color, name in [(1, BLUE, "R"), (2, TEAL, "2R")][:s-5]:
            def current(w):
                return 2 / sqrt(ratio**2 + (2.5*(w-1/w))**2) if w else 0
            g.trace(current, color)
            g.dot(1, current(1), color)
            g.label(1.18, current(1)+.11, name, color)


@diagram
def rebuild(b, s):
    """The positive and negative halves of a rectangular spectrum form a pair."""
    g = Graph(b, (-3.2, 3.2), (0, 1.4), (89, 63, 802, 192))
    if s >= 1:
        g.area((-2, 0), (-2, 1), (2, 1), (2, 0))
    g.axes([-2, 2] if s else [], [], "ω (rad/s)", "X(ω)")
    if s >= 1:
        g.line((-2, 0), (-2, 1), (2, 1), (2, 0))
        g.label(-2.26, 1, "1")
    if s >= 2:
        for x in (-1.1, 1.1):
            g.dash((x, 0), (x, 1), TEAL)
            g.dot(x, 1, TEAL)
    if s >= 3:
        h = Graph(b, (-7.0, 7.0), (-.18, .84), (89, 293, 802, 429))
        h.axes([], [], "t (s)", "x(t)")
        h.trace(lambda t: sin(2*t)/(pi*t) if abs(t)>1e-8 else 2/pi, color=TEAL)
        if s >= 4:
            h.dot(0, 2/pi, RED)
            h.label(.58, .70, "2/π", RED, 26, "lm")


@diagram
def mixshift(b, s):
    g = Graph(b, (-4.8, 4.8), (0, 1.22), (84, 80, 802, 196))
    g.area((-1,0), (0,1), (1,0))
    g.axes([(0,"0")], [], "ω (rad/s)", "X(ω)")
    g.line((-1,0), (0,1), (1,0))
    if s == 0:
        return
    out = Graph(b, (-4.8, 4.8), (0, 1.22), (84, 300, 802, 416))
    out.axes([(3,"ωc")] + ([(-3,"−ωc")] if s >= 2 else []),
             [], "ω (rad/s)", ("|Y(ω)|" if s >= 3 else "Y(ω)" if s == 2 else "X(ω − ωc)"))
    for x in ([3,-3] if s>=2 else [3]):
        height = 1 if s == 1 else .5
        out.area((x-1,0),(x,height),(x+1,0),color=MINT)
        out.line((x-1,0),(x,height),(x+1,0),color=TEAL)
        if s >= 4 or (s == 3 and x > 0):
            out.label(x, .95, "+π/2" if x < 0 else "−π/2", RED, 27)


@diagram
def testsystem(b, s):
    # The only difference between the two plots is a delay and the gain.
    for i, label in enumerate(["x(t)", "y(t)"]):
        g = Graph(b, (0, 6.4), (0, 6.6), (177, 44+i*232, 864, 190+i*232))
        g.axes((1, 2, 3, 4, 5, 6), [], "t (s)", label, side=True)
        if not s and i:
            continue
        t = (3 if s >= 3 else 1) + i
        height = (3 if s == 2 else 1)*(i+1)
        g.area((t,0), (t,height), (t+1,height), (t+1,0), color=MINT if i else SKY)
        g.line((t,0), (t,height), (t+1,height), (t+1,0), color=TEAL if i else BLUE)
        g.label(t+1.22, height, str(height), TEAL if i else BLUE, 26, "lm")
        if s >= 4:
            g.dot(t+.5, height, RED)
    if s >= 4:
        b.arrow((555, 192), (649, 323), RED)
        b.text(710, 255, "1 s later", RED, 26)


@diagram
def slice(b, s):
    def height(t):
        return .84 + .3*sin(t*2.1) - .19*cos(3*t)
    g = Graph(b, (-.53, 3.5), (0, 1.53), (122, 60, 853, 210))
    g.axes([], [], "τ (s)", "x(τ)")
    tau = 1.25
    if s >= 5:
        g.shade(height, 1, 2, MINT)
        for x, label in [(1, "t − 1"), (2, "t")]:
            g.dash((x, 0), (x, height(x)))
            g.label(x, -.25, label)
    g.trace(height)
    if s >= 1:
        left, right = tau-.04, tau+.04
        g.area((left,0),(left,height(tau)), (right,height(tau)),(right,0),color=ROSE)
        g.line((left,0),(left,height(tau)),(right,height(tau)),(right,0), color=RED,width=3)
        if s < 5:
            g.label(tau, -.26, "τ", RED, 27)
    if s < 2:
        return
    z = Graph(b, g.x, (0, 1.4), (122, 318, 853, 421))
    a = tau if s >= 3 else 0
    z.area((a,0),(a,1),(a+1,1),(a+1,0), color=MINT)
    z.axes([], [], "t (s)", "h(t − τ)" if a else "h(t)")
    z.line((a,0),(a,1),(a+1,1),(a+1,0), color=TEAL)
    z.label(a, -.34, "τ" if a else "0", TEAL, 24)
    z.label(a+1, -.34, "τ + 1" if a else "1", TEAL, 24)
    if s >= 4:
        z.dash((2, 0), (2, 1.35), RED)
        z.label(2, 1.62, "t", RED, 25)


@diagram
def linespectrum(b, s):
    g = Graph(b, (-3.5, 3.5), (-4.6, 4.6), (94, 62, 802, 208))
    g.axes([], [], "t (s)", "x(t)")
    if s < -1:
        return
    g.trace(lambda t: 4*cos(3*t))
    if s >= 0:
        g.label(-.43, 4.68, "4")
    if s <= 0:
        return
    h = Graph(b, (-5.2, 5.2), (0, 1.25), (94, 275, 802, 429))
    h.axes([3]+([-3] if s >= 2 else []), [], "ω (rad/s)", "X(ω)")
    for x in ([3, -3] if s >= 2 else [3]):
        if s >= (3 if x > 0 else 4):
            b.arrow(h(x,0), h(x,1), TEAL)
            h.label(x, 1.19, "4π", TEAL, 26)
        else:
            h.dot(x, 0, BLUE)


@diagram
def filterblock(b, s):
    if s < 3:
        b.source(245, 99, 365)
        b.resistor((245,99), (678,99))
        b.wire((245,365), (678,365))
        b.capacitor(678,234,99,365,0)
        b.text(460,43,"R")
        b.text(577,233,"C")
        if s >= 1:
            b.text(153,232,"x(t)", BLUE,31)
        b.text(795,232,"v(t)", TEAL,31)
        b.text(793,167,"+",RED,33)
        b.text(793,297,"−",INK,33)
        if s == 2:
            b.text(471,418,"Discharged",TEAL,29)
    else:
        b.text(129,105,"X(s)",BLUE,30)
        b.arrow((188,105),(325,105))
        block(b,480,105,302,97,"2 / (s + 2)")
        b.arrow((633,105),(772,105),TEAL)
        b.text(830,105,"V(s)",TEAL,30)
        if s >= 4:
            g=Graph(b, (-3.6,1.1), (-1,1), (211,252,749,432))
            g.axes([-2], [], "Re(s)", "Im(s)")
            x,y=g(-2,0)
            b.wire((x-10,y-10), (x+10,y+10), color=RED,width=6)
            b.wire((x-10,y+10), (x+10,y-10), color=RED,width=6)


@diagram
def meterpower(b,s):
    """The blue return wire and the supply lead are distinct current paths."""
    block(b,134,158,166,82,"Sensor",TEAL)
    b.wire((216,158),(365,158))
    b.wire((365,78),(365,342),(603,210),(365,78))
    b.text(398,158,"+",INK,33)
    b.text(398,262,"−",INK,33)
    b.wire((603,210),(826,210))
    b.circle(664,210)
    b.wire((365,262),(297,262),(297,381),(664,381),(664,210),color=BLUE)
    b.resistor((826,210),(826,381))
    b.ground(826,381)
    b.text(751,302,"10 kΩ",INK)
    b.text(830,160,"Meter",INK)
    if s>=1:
        b.text(290,117,"0 A",TEAL,26)
        b.text(134,240,"2 V",TEAL,28)
    if s>=2:
        b.text(674,167,"1 V" if s>=6 else "?" if s==5 else "2 V",RED if s>=5 else TEAL,30)
    if s>=3:
        b.arrow((870,249),(870,338),BLUE)
        b.text(815,75,"0.1 mA" if s>=6 else "Needs 0.2 mA" if s==5 else "0.2 mA",BLUE,29)
    if s>=4:
        b.wire((465,65),(465,135),color=RED)
        b.arrow((465,74),(465,132),RED)
        b.text(467,39,"Power supply",RED,27)
    if s>=5:
        b.text(469,430,"Current limit   0.1 mA",RED,27)


@diagram
def gaplaw(b,s):
    if s<4:
        b.source(208,94,348)
        b.text(113,221,"8 V",BLUE,29)
        b.resistor((208,94),(715,94))
        b.text(461,46,"R")
        b.capacitor(715,221,94,348,0)
        b.text(602,221,"C")
        b.wire((715,348),(208,348))
        b.text(840,221,"v",TEAL,32)
        b.text(839,163,"+",TEAL,30)
        b.text(839,279,"−",TEAL,30)
        if s>=1:
            b.arrow((254,68),(363,68),BLUE)
            b.text(307,33,"i",BLUE,30)
        if s>=2:
            b.arrow((752,110),(752,185),BLUE)
            b.text(775,146,"i",BLUE,30)
        if s>=3:
            b.text(388,142,"+",RED,31)
            b.text(535,142,"−",INK,31)
            b.text(461,142,"g",RED,31)
        return
    g=Graph(b,(0,4),(0,8.9),(137,79,843,399))
    g.axes([(1,"RC")],[2,8],"t (s)","v (V)")
    g.dash((0,8),(4,8),BLUE)
    g.dot(0,2,TEAL)
    if s<6:
        b.arrow(g(.34,2),g(.34,8),RED)
        if s>=5:
            g.label(.68,5,"6 V",RED)
        g.dash((0,2),(.34,2))
    else:
        def voltage(t):return 8-6*exp(-t)
        g.trace(voltage,TEAL)
        g.label(1.8,5.9,"v(t)",TEAL)
        if s>=7:
            for x in (.38,1,1.68):
                g.line((x,8),(x,voltage(x)),color=RED,width=4)
                g.dot(x,voltage(x),RED)
            g.label(.68,8.59,"Gap",RED)


@diagram
def phasepower(b,s):
    phase=pi/2 if s>=3 else pi/3
    g=Graph(b,(-.03,2*pi),(-1.25,1.25),(150,61,840,237))
    v=lambda t:cos(t)
    i=lambda t:cos(t-phase)
    if s>=1:
        for a,z in ((pi/2,pi/2+phase),(3*pi/2,3*pi/2+phase)):
            g.area((a,-1.16),(a,1.16),(z,1.16),(z,-1.16),color=ROSE)
    g.axes([],[],"t (s)","Amplitude",side=True)
    g.trace(v,BLUE,start=0)
    g.trace(i,TEAL,start=0)
    b.text(75,85,"v (V)",BLUE,27)
    b.text(75,210,"i (A)",TEAL,27)
    if s>=2:
        g.dash((phase,1),(phase,1.59))
        g.line((0,1.41),(phase,1.41),color=INK,width=3)
        g.label(phase/2,1.78,"90°" if s>=3 else "φ")
    if s>=4:
        h=Graph(b,(0,2*pi),(-.62,.62),(150,291,840,445))
        power=lambda t:v(t)*i(t)
        for j in range(4):
            h.shade(power,j*pi/2,(j+1)*pi/2,MINT if not j%2 else ROSE)
        h.axes([],[],"t (s)","p (W)",side=True)
        h.trace(power,INK)


@diagram
def evens(b,s):
    # All three rows use the same horizontal scale. In a half-period the
    # square wave switches sign while the even harmonic repeats.
    k=3 if s>=4 else 2
    def row(label,top):
        g=Graph(b,(0,2*pi),(-1.32,1.32),(169,top,833,top+104))
        g.axes([],[],"θ (rad)",label,side=True)
        g.dash((pi,-1.26),(pi,1.26))
        return g
    g=row("x",42)
    g.line((0,1),(pi,1),(pi,-1),(2*pi,-1),color=BLUE)
    g.label(2*pi,-.61,"2π")
    if s>=1:
        g.label(pi-.23,1.82,"π")
        for x in (.3*pi,1.3*pi):
            g.dot(x,1 if x<pi else -1,RED)
    if s>=2:
        h=row(f"sin({k}θ)",192)
        h.trace(lambda t:sin(k*t),TEAL)
    if s==3 or s>=5:
        q=row("Product",342)
        product=lambda t:(1 if t<pi else -1)*sin(k*t)
        for j in range(2*k):
            lo,hi=j*pi/k,(j+1)*pi/k
            q.shade(product,lo,hi,MINT if product((lo+hi)/2)>0 else ROSE)
        q.trace(product,INK)
        for x in (.3*pi,1.3*pi):
            q.dot(x,product(x),RED)


@diagram
def polecancel(b,s):
    g=Graph(b,(-4,5),(-2,2),(89,103,832,399))
    if s==4:
        g.area((-2,-2),(-2,2),(5,2),(5,-2),color=MINT)
        g.dash((-2,-2),(-2,2),TEAL)
    g.axes([],[],"Re(s)","Im(s)")
    for x in [3,-2]:
        if s<(1 if x==3 else 2):continue
        if s in (3,4) and x==3:continue
        a,z=g(x,0)
        b.wire((a-11,z-11),(a+11,z+11),color=RED,width=5)
        b.wire((a-11,z+11),(a+11,z-11),color=RED,width=5)
        g.label(x,-.55,"+3" if x>0 else "−2",RED)
    if s==3:
        a,z=g(3,0)
        b.circle(a,z,10,BLUE,WHITE)
        g.label(3,.65,"Removable",BLUE)
        g.label(3,-.55,"+3")
    if s==5:
        # The two locations are 0.01 apart. Use a magnified interval.
        b.text(596,28,"Near +3",INK,24)
        b.wire((487,92),(712,92),color=GREY,width=3)
        b.wire((518,82),(538,102),color=RED,width=5)
        b.wire((518,102),(538,82),color=RED,width=5)
        b.circle(667,92,10,BLUE,WHITE)
        b.text(528,138,"3",RED,25)
        b.text(667,138,"3.01",BLUE,25)


# Small changes of one assumption. Keep the original coordinates for comparison.
@diagram
def conditions(b,s):
    top, bottom=93,369
    if s>=1:
        b.source(272,top,bottom)
    for y,mark in [(top,"A"),(bottom,"B")]:
        b.wire((272,y),(688,y))
        b.circle(480,y,7)
        b.text(480,y+(-36 if y==top else 37),mark,INK,28)
    if s>=2:
        b.text(182,231,"5 V",BLUE,30)
    if s>=3:
        b.source(688,top,bottom)
    if s>=4:
        b.text(778,231,"3 V" if s<6 else "5 V",RED if s<6 else BLUE,30)
    if s>=5:
        b.arrow((369,303),(369,157),TEAL)
        b.arrow((591,157),(591,303),TEAL)


@diagram
def balance(b,s):
    b.circle(480,233,8)
    for i,x in enumerate([146,814],1):
        b.wire((x,233),(480,233))
        b.circle(x,233,7,INK,WHITE)
        if s>=i:
            center=(x+480)/2
            b.circle(center,233,40,INK,WHITE)
            b.arrow((center-23,233),(center+23,233),BLUE)
            b.text(center,149,"2 mA" if i==1 else "1 mA",BLUE,30)
    b.text(480,288,"Junction",INK,26)


@diagram
def rotation(b,s):
    g=Graph(b,(-2,7),(-.7,6.75),(215,58,647,416))
    g.axes((),(),"Re","Im")
    if not s:
        return
    q=sqrt(3)
    if 3<=s<=5:
        b.arrow(g(0,0),g(3*q,3),GREY if s>=4 else TEAL,5)
    if s in (1,2,3,6):
        b.arrow(g(0,0),g(q,1),BLUE,6)
        g.label(1.38,1.7,"z",BLUE,30)
        if s>=2:
            g.label(2.68,.58,"30°",BLUE)
    if s>=4:
        b.arrow(g(0,0),g(0,6),TEAL if s<6 else GREY,6)
        if s>=5:
            g.label(.7,5.9,"j6",TEAL if s==5 else GREY,27)
        if s<6:
            x,y=g(0,0)
            b.pen.arc((x-99,y-99,x+99,y+99),-90,-30,AMBER,4)
            g.label(1.54,2.42,"60°",AMBER)


@diagram
def loadcurve(b,s):
    b.source(126,132,365)
    b.text(51,245,"6 V",INK,26)
    b.resistor((126,132),(384,132))
    b.text(254,87,"1 kΩ",INK,26)
    b.resistor((384,132),(384,365),TEAL)
    b.wire((126,365),(384,365))
    b.arrow((176,183),(249,183),BLUE)
    b.text(277,183,"i",BLUE,29)
    b.text(337,197,"+",TEAL,27)
    b.text(337,294,"−",TEAL,27)
    b.text(337,246,"v",TEAL,31)
    if not s:
        return
    g=Graph(b,(0,6), (0,10.2),(536,81,839,369))
    g.axes((0,2,3,4,6), (4,8) if s>=2 else (), "v (V)","P (mW)")
    if s>=5:
        g.trace(lambda u:u*(6-u),width=4)
    for v,mark,show in [(2,1,2),(4,3,4),(3,6,7)]:
        if s<mark:
            continue
        power=v*(6-v)
        color=RED if v==3 else TEAL
        if s==mark:
            g.line((v,-.36),(v,.36),color=color,width=6)
        if s>=show:
            g.dash((v,0),(v,power))
            g.dot(v,power,color)
    if s>=7:
        g.label(3,10,"9",RED)


@diagram
def periods(b,s):
    for i,hz in enumerate([2,sqrt(2) if s==2 else 3]):
        g=Graph(b,(0,1.1),(-1.25,1.25),(158,56+i*222,812,194+i*222))
        g.axes((0,) if i else (),(), "t (s)","Amplitude",size=23)
        if i:
            g.label(1,-1.53,"1",INK,23)
        color=TEAL if i else BLUE
        g.trace(lambda t:cos(2*pi*hz*t),color)
        b.text(82,127+i*222,"2 Hz" if not i else "√2 Hz" if s==2 else "3 Hz",color,25)
        if s:
            g.dash((1,-1.22),(1,1.22))
            g.dot(0,1,color)
            g.dot(1,cos(2*pi*hz),color)
            if s==1 or not i:
                g.label(.50,1.47,f"{i+2} cycles",color,23)


@diagram
def duality(b,s):
    # Show the symmetric case first. Move the pulse, then reflect the support.
    left=Graph(b,(-2.6,2.6),(-.24,1.5),(69,135,399,344))
    left.axes((),(),"t","x(t)")
    a,c=(.6,2) if s>=3 else (-.7,.7)
    left.line((-2.6,0),(a,0),(a,1),(c,1),(c,0),(2.6,0))
    if s>=1:
        scale=2*pi
        right=Graph(b,(-2.6,2.6),(-.24*scale,1.5*scale),(543,135,873,344))
        right.axes((),(),"ω","Transform of X(t)")
        if s>=2:
            left.label((a+c)/2 if a>0 else -.31,1.21,"1",BLUE)
        if s in (2,4):
            right.line((-2.6,0),(-c,0),(-c,scale),(-a,scale),(-a,0),(2.6,0),color=TEAL)
            right.label(-(a+c)/2 if a>0 else -.45,1.21*scale,"2π",TEAL)


@diagram
def advance(b,s):
    g=Graph(b,(-.65,.85),(-1.3,1.3),(101,65,824,407))
    offset=.37 if s<3 else .25
    g.axes((),(), "t" if s<3 else "t (ms)", "Amplitude")
    g.label(0,-1.49,"0",INK,25)
    if s>=1:
        g.trace(lambda t:cos(2*pi*t),GREY)
        g.dot(0,1,GREY)
    if s>=2:
        g.dash((-offset,1),(-offset,-1.32))
        g.label(-offset,-1.49,"−a" if s<3 else "−0.25",INK,25)
        g.trace(lambda t:cos(2*pi*(t+offset)),BLUE)
        g.dot(-offset,1,BLUE)
        b.arrow(g(-.014,1.23),g(-offset+.01,1.23),BLUE,4)


@diagram
def edge(b,s):
    g=Graph(b,(0,2.04),(-1.3,1.35),(94,68,797,382))
    g.axes((),(),"Bt (cycles)","x(t)")
    for i in (0,1,2):
        g.label(i,-1.53,str(i),INK,24)
    if s>=1:
        g.trace(lambda t:sin(2*pi*t),BLUE)
    if s==3:
        g.line((0,0),(2,0),color=TEAL,width=6)
    if s>=2:
        rate=3 if s>=4 else 2
        for j in range(2*rate+1):
            u=j/rate
            y=sin(2*pi*u)
            if abs(y)>.05:
                g.line((u,0),(u,y),color=RED,width=3)
            g.dot(u,y,RED)
