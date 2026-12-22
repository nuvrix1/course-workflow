"""Draw additional checkpoint situations. Only givens appear in the diagrams."""
from math import cos, exp, pi, sin, sqrt
from xml.etree.ElementTree import indent, tostring
from checkpoint_art import Drawing, BLUE, MAGENTA, INK, GRAY, OUT


class Picture(Drawing):
    def __init__(self, unit, number, height, description):
        super().__init__(unit*10+number,height,description)
        self.name=f"cp{unit:02}-{number}"

    def save(self):
        indent(self.svg)
        (OUT/(self.name+".svg")).write_text(tostring(self.svg,encoding="unicode")+"\n")

    def source(self, x, y, label, current=False):
        self.circle(x,y,22,INK,"white")
        if current:
            self.arrow(x,y+13,x,y-13,BLUE)
        else:
            self.text(x,y-9,"+",BLUE)
            self.text(x,y+9,"−",INK)
        self.text(x-30,y,label,INK,16,"end")

    def ground(self,x,y):
        self.line(f"M{x} {y} v8 m-14 0 h28 m-24 5 h20 m-15 5 h10",INK,2)

    def coil(self,x,y):
        self.line(f"M{x} {y-32}"+" a8 8 0 0 1 0 16"*4,BLUE,2.6)

    def lines(self,points,color=BLUE,width=2.6,dash=None):
        self.line('M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in points),color,width,dash)

    def curve(self,func,lo=0,hi=1,color=BLUE,dash=None):
        self.lines([func(lo+(hi-lo)*i/300) for i in range(301)],color,dash=dash)


def dc():
    d=Picture(1,2,206,"15 V source with a 2 kΩ upper resistor, junction A, and a 3 kΩ lower resistor to ground.")
    d.line("M94 174 V48 H164 M224 48 H282 V71 M282 131 V174 H94")
    d.source(94,111,"15 V")
    d.resistor(194,48,True)
    d.resistor(282,101)
    d.text(194,18,"2 kΩ")
    d.circle(282,48)
    d.text(307,45,"A",BLUE)
    d.text(330,101,"3 kΩ")
    d.ground(190,174)
    d.save()

    d=Picture(1,3,228,"Complex plane. The tip of the arrow from the origin lies three units left and four units above the origin.")
    d.arrow(45,161,347,161)
    d.arrow(206,211,206,12)
    d.text(370,161,"Re")
    d.text(231,19,"Im")
    d.line("M110 161 V33 H206",GRAY,1.5,"4 5")
    d.arrow(206,161,110,33,BLUE,3)
    d.text(91,33,"z",BLUE,20)
    d.text(110,183,"−3")
    d.text(223,43,"4")
    d.text(218,181,"0")
    d.save()

    d=Picture(2,2,124,"Node X connects through two equal 2 kΩ resistors to fixed potentials of 8 V and 2 V.")
    d.line("M40 66 H90 M150 66 H250 M310 66 H360")
    for x in (120,280):
        d.resistor(x,66,True)
        d.text(x,31,"2 kΩ")
    for x,label in ((40,"8 V"),(200,"X"),(360,"2 V")):
        d.circle(x,66)
        d.text(x,96,label,BLUE)
    d.save()

    d=Picture(2,3,210,"A 9 mA current source feeds A. The resistor current i x and the dependent source current 2 i x point down from A to ground.")
    d.line("M93 172 V38 H315 V67 M315 143 V172 H93 M201 38 V75 M201 135 V172")
    d.source(93,105,"9 mA",True)
    d.resistor(201,105)
    d.circle(201,38)
    d.text(201,14,"A",BLUE)
    d.text(162,105,"1 kΩ")
    d.arrow(230,67,230,122,BLUE)
    d.text(250,97,"iₓ",BLUE,19)
    d.line("M315 67 L340 105 315 143 290 105 Z",INK)
    d.arrow(315,85,315,124,BLUE)
    d.text(369,105,"2iₓ",BLUE)
    d.ground(201,172)
    d.save()

    d=Picture(3,2,191,"Two measurements on the terminal curve. With zero current the voltage is 12 V. With zero voltage the current is 4 mA.")
    d.arrow(54,146,340,146)
    d.arrow(54,146,54,14)
    d.line("M54 40 L305 146",BLUE,2.7)
    d.circle(54,40,4,BLUE,BLUE)
    d.circle(305,146,4,BLUE,BLUE)
    d.text(32,40,"12")
    d.text(38,156,"0")
    d.text(300,168,"4")
    d.text(113,16,"Voltage (V)")
    d.text(367,146,"i (mA)")
    d.save()

    d=Picture(3,3,235,"1 V at the noninverting input. A 6 kΩ feedback resistor and a 2 kΩ resistor to ground meet at the inverting input.")
    d.line("M150 12 L150 136 260 74 Z")
    d.text(169,47,"+");d.text(169,101,"−")
    d.line("M77 47 H150 M150 101 H134 V178 H185 M245 178 H305 V74 M260 74 H351")
    d.circle(77,47)
    d.text(49,47,"1 V",BLUE)
    d.text(348,47,"Output",BLUE)
    d.circle(351,74);d.circle(305,74);d.circle(134,178)
    d.resistor(215,178,True);d.text(215,207,"6 kΩ")
    d.line("M134 178 H115 M55 178 H34 V194")
    d.resistor(85,178,True);d.text(85,147,"2 kΩ")
    d.ground(34,194)
    d.save()

    d=Picture(4,2,227,"6 V supply and two 2 kΩ resistors form a divider. The 50 µF capacitor from the junction to ground starts at 8 V.")
    d.line("M75 187 V52 H117 M177 52 H334 V110 M334 128 V187 H75 M220 52 V89 M220 149 V187")
    d.source(75,119,"6 V")
    d.resistor(147,52,True);d.text(147,22,"2 kΩ")
    d.resistor(220,119);d.text(176,119,"2 kΩ")
    d.circle(220,52);d.circle(220,187);d.ground(220,187)
    d.line("M306 110 H362 M306 128 H362",BLUE,3)
    d.text(334,22,"Initially 8 V",BLUE)
    d.text(275,119,"50 µF",INK,16)
    d.save()

    d=Picture(4,3,199,"Series 4 Ω resistor and 2 H inductor. Current enters the top of the inductor. Its upper terminal is marked positive.")
    d.line("M122 168 V42 H169 M229 42 H293 V73 M293 137 V168 H122")
    d.source(122,105,"12 V to 4 V")
    d.resistor(199,42,True);d.text(199,16,"4 Ω")
    d.coil(293,105)
    d.text(345,105,"2 H")
    d.text(317,68,"+");d.text(317,144,"−")
    d.arrow(257,75,257,137,BLUE)
    d.text(210,104,"3 A",BLUE)
    d.save()


def ac():
    d=Picture(5,2,172,"A falling voltage source starts at 6 V. The capacitor in the series RC circuit starts at 2 V.")
    d.line("M97 138 V45 H175 M235 45 H310 V84 M310 100 V138 H97")
    d.source(97,92,"6 exp(−t)")
    d.resistor(205,45,True)
    d.text(205,17,"R")
    d.line("M286 84 H334 M286 100 H334",BLUE,3)
    d.text(226,92,"Initially 2 V",BLUE)
    d.text(356,92,"C")
    d.save()

    d=Picture(5,3,190,"One full cycle. The 6 V cosine begins at its peak. The 8 V negative sine begins at zero and falls.")
    d.arrow(33,100,366,100)
    d.arrow(39,169,39,13)
    d.text(54,16,"Voltage (V)",INK,17,"start")
    d.text(379,97,"t")
    d.wave(39,355,100,46,1,BLUE)
    d.wave(39,355,100,61,1,MAGENTA,pi/2,"7 4")
    d.text(98,45,"6 cos(ωt)",BLUE)
    d.text(288,16,"−8 sin(ωt)",MAGENTA)
    d.text(31,122,"0")
    d.save()

    d=Picture(6,2,205,"A series circuit contains a 6 Ω resistor, a 20 mH inductor and a 50 µF capacitor.")
    d.line("M90 173 V47 H164 M224 47 H304 V66 M304 130 V173 H227 M211 173 H90")
    d.circle(90,109,23,INK,"white");d.wave(73,107,109,10,1,BLUE,-pi/2)
    d.text(45,109,"AC",BLUE)
    d.resistor(194,47,True);d.text(194,20,"6 Ω")
    d.coil(304,98);d.text(250,98,"20 mH")
    d.line("M211 151 V195 M227 151 V195",MAGENTA,3)
    d.text(161,145,"50 µF")
    d.save()

    d=Picture(6,3,186,"24 V RMS source. Its internal impedance is 8 minus j6 ohms, in series with the adjustable load.")
    d.line("M107 152 V52 H155 M263 52 H334 V83 M334 129 V152 H107")
    d.circle(107,102,23,INK,"white");d.wave(90,124,102,10,1,BLUE,-pi/2)
    d.text(48,90,"24 V",BLUE);d.text(48,114,"RMS",BLUE)
    d.box(155,31,108,42,"8 − j6 Ω",INK)
    d.box(297,83,74,46,"Load")
    d.save()

    d=Picture(7,2,212,"Current amplitude versus angular frequency for two series circuits. A tall narrow peak and a shorter broad peak occur at the same frequency.")
    d.arrow(34,180,370,180)
    d.arrow(34,180,34,11)
    d.text(50,17,"Peak current (A)",INK,17,"start")
    d.text(347,198,"ω (rad/s)")
    for r,col in [(.29,BLUE),(.87,MAGENTA)]:
        d.curve(lambda w:(34+146*w,180-148*.29/sqrt(r*r+(w-1/w)**2)),.002,2.25,col)
    d.line("M180 32 V180",GRAY,1.4,"4 5")
    d.text(180,196,"ω₀")
    d.save()

    d=Picture(7,3,159,"At 5 radians per second, the gain is one half with zero phase. At 10 radians per second the gain is one quarter with negative 90 degrees of phase.")
    d.line("M30 51 H370 M30 95 H370",GRAY,1.2)
    for y,row,col in [(26,("ω (rad/s)","Gain","Phase"),INK),
                      (72,("5","0.5","0°"),BLUE),(120,("10","0.25","−90°"),MAGENTA)]:
        for x,v in zip((94,202,311),row):
            d.text(x,y,v,col,18)
    d.save()



def signals():
    d=Picture(8,2,172,"4 V pulses lasting 1 ms start at 0, 4 and 8 ms.")
    d.arrow(31,122,337,122)
    d.arrow(38,126,38,16)
    d.line("M38 122 V36 H70 V122 H166 V36 H198 V122 H294 V36 H326 V122",BLUE,2.6)
    for t in [0,1,4,5,8,9]:
        d.text(38+32*t,144,t)
    d.text(19,36,"4")
    d.text(95,15,"Voltage (V)")
    d.text(367,122,"t (ms)")
    d.save()

    d=Picture(8,3,184,"Lines at harmonic index minus one, zero and one have magnitudes 2, 1 and 2 respectively. The DC line is removed.")
    d.arrow(39,139,363,139)
    d.arrow(39,139,39,38)
    d.text(10,15,"Magnitude (V)",INK,17,"start")
    d.text(381,139,"n")
    for i,x,h,col in [(-1,96,80,BLUE),(0,200,40,MAGENTA),(1,304,80,BLUE)]:
        d.line(f"M{x} 139 v-{h}",col,3)
        d.circle(x,139-h,3,col,col)
        d.text(x,163,str(i).replace("-","−"))
        d.text(x,121-h,1 if i==0 else 2,col)
    d.text(200,46,"Blocked",MAGENTA)
    d.save()

    d=Picture(9,2,181,"The original 2 V pulse runs from −1 s to 1 s. The delayed copy runs from 2 s to 4 s.")
    d.arrow(28,130,341,130)
    d.arrow(106,130,106,34)
    d.text(375,130,"t (s)")
    d.line("M56 130 V51 H156 V130",BLUE,3)
    d.line("M206 130 V51 H306 V130",MAGENTA,3)
    d.text(106,15,"Voltage (V)")
    d.text(35,51,"2")
    d.text(131,77,"x(t)",BLUE)
    d.text(256,77,"y(t)",MAGENTA)
    for i in [-1,0,1,2,3,4]:
        d.text(106+50*i,154,str(i).replace("-","−"))
    d.save()

    d=Picture(9,3,192,"The squared magnitude is a triangle with height one at zero and zeros at minus ten and plus ten hertz.")
    d.arrow(24,143,344,143)
    d.arrow(184,143,184,18)
    d.text(370,143,"f (Hz)")
    d.text(200,19,"|X(f)|²",INK,17,"start")
    d.line("M46 143 L184 42 322 143",BLUE,3)
    d.text(165,31,"1",BLUE)
    for x,t in zip((46,184,322),("−10",0,10)):
        d.text(x,167,t)
    d.save()

    d=Picture(10,2,221,"The unwrapped phase decreases along a straight line from the origin to negative 6 radians at 4000 radians per second.")
    d.arrow(59,59,361,59)
    d.arrow(59,190,59,15)
    d.line("M59 59 L340 185",BLUE,3)
    d.line("M303 59 V168 H59",GRAY,1.5,"4 4")
    d.circle(303,168,4,BLUE,BLUE)
    d.text(74,16,"Phase (rad)",INK,17,"start")
    d.text(32,168,"−6")
    d.text(42,58,"0")
    d.text(303,34,"4000")
    d.text(351,83,"ω (rad/s)")
    d.save()

    d=Picture(10,3,175,"The message passes through two multipliers driven by the same 30 kHz cosine, followed by a low-pass filter.")
    d.text(25,51,"x(t)");d.arrow(47,51,81,51)
    for x in (100,200):
        d.circle(x,51,18,INK,"white")
        d.text(x,51,"×",BLUE,20)
        d.arrow(x,116,x,70,BLUE)
    d.line("M100 116 H200")
    d.text(151,144,"30 kHz cosine",BLUE)
    d.arrow(118,51,181,51)
    d.arrow(218,51,262,51)
    d.box(263,23,102,56,"Low pass")
    d.arrow(365,51,392,51)
    d.save()

    d=Picture(11,2,240,"The input rectangle has height two and width three. The impulse response has height one and width one. Both start at zero.")
    for i,(name,w,h,col) in enumerate([("x(t)",3,56,BLUE),("h(t)",1,28,MAGENTA)]):
        y=84+113*i
        d.text(128,y-h-15,name,col)
        d.arrow(48,y,356,y)
        d.arrow(100,y+4,100,y-h-19)
        d.text(370,y,"t")
        d.line(f"M100 {y} v-{h} h{w*70} v{h}",col,2.7)
        d.text(83,y-h,h//28)
        d.text(100,y+20,"0")
        d.text(100+70*w,y+20,w)
    d.save()

    d=Picture(11,3,194,"Input of height two from zero to one, then zero until time two, then negative one from two to five.")
    d.arrow(34,102,364,102);d.text(378,102,"t")
    d.arrow(62,147,62,12)
    d.text(90,14,"x(t)")
    d.line("M62 102 V36 H115 V102 H168",BLUE,2.8)
    d.line("M168 102 V135 H327 V102",MAGENTA,2.8)
    d.text(42,36,"2",BLUE)
    d.text(38,135,"−1",MAGENTA)
    d.line("M62 135 H168",GRAY,1.3,"4 4")
    d.text(77,121,"0")
    for i in (1,2,5):
        d.text(62+53*i,123 if i==1 else 82,i)
    d.save()

    d=Picture(12,2,178,"The step response jumps to 3 at zero, decreases linearly to 1 at time two, then remains at 1.")
    d.arrow(25,135,367,135);d.text(382,135,"t")
    d.arrow(95,135,95,11)
    d.text(122,14,"s(t)")
    d.line("M31 135 H95 V33 L243 101 H342",BLUE,3)
    d.line("M243 101 V135",GRAY,1.5,"4 4")
    d.text(76,33,"3")
    d.text(76,101,"1")
    d.line("M95 101 H243",GRAY,1.3,"4 4")
    d.text(95,155,"0");d.text(243,155,"2")
    d.save()

    d=Picture(12,3,179,"Samples of an 11 kHz cosine at 12 kHz. The graph shows sample indices zero through twelve.")
    d.arrow(25,87,363,87);d.text(378,87,"n")
    d.arrow(36,147,36,10)
    d.text(66,14,"x[n]")
    d.text(16,32,"1")
    d.text(16,142,"−1")
    for n in range(13):
        x=36+n*25
        y=87-55*cos(2*pi*11*n/12)
        d.line(f"M{x} 87 V{y}",GRAY,1.5)
        d.circle(x,y,3.4,BLUE,BLUE)
    for i in (0,6,12):
        d.text(36+25*i,162,i)
    d.save()


def systems():
    d=Picture(13,2,160,"A unit-height pulse is zero except between times one and four.")
    d.arrow(29,114,365,114);d.text(380,114,"t")
    d.arrow(60,114,60,12)
    d.text(85,13,"x(t)")
    d.line("M118 114 V33 H292 V114",BLUE,3)
    d.text(41,33,"1",BLUE)
    d.line("M60 33 H118",GRAY,1.3,"4 4")
    for i in (0,1,4):
        d.text(60+58*i,137,i)
    d.save()

    d=Picture(13,3,182,"The impulse response is zero until time one. There it jumps to 4 and decays exponentially.")
    d.arrow(26,133,356,133);d.text(376,133,"t")
    d.arrow(45,133,45,12)
    d.line("M38 133 H134 V29",BLUE,2.6)
    d.curve(lambda x:(134+89*x,133-104*exp(-2*x)),0,2.3)
    d.line("M45 29 H134",GRAY,1.3,"4 4")
    d.text(24,29,"4",BLUE)
    d.text(45,156,"0");d.text(134,156,"1")
    d.text(78,13,"h(t)",BLUE,17)
    d.save()

    d=Picture(14,2,193,"RC loop with a 6 V source, switch, resistor and capacitor. The capacitor starts at 2 V.")
    d.line("M74 165 V68 H116 M162 68 H194 M254 68 H318 V106 M318 122 V165 H74")
    d.line("M116 68 L159 38")
    d.circle(116,68);d.circle(162,68)
    d.source(74,116,"6 V")
    d.resistor(224,68,True)
    d.text(224,36,"R")
    d.line("M294 106 H342 M294 122 H342",BLUE,3)
    d.text(226,114,"Initially 2 V",BLUE)
    d.text(359,114,"C")
    d.save()

    d=Picture(14,3,194,"Reference enters a summing junction. The plant is 2 over s plus 4. The output returns through gain K to a positive input at the junction.")
    d.text(26,49,"R");d.arrow(43,49,84,49)
    d.circle(102,49,17,INK,"white")
    d.text(75,23,"+",BLUE,20);d.text(76,78,"+",BLUE,20)
    d.arrow(119,49,165,49)
    d.box(166,22,109,54,"2 / (s + 4)")
    d.arrow(275,49,359,49)
    d.text(378,49,"Y")
    d.circle(316,49)
    d.line("M316 49 V146 H274")
    d.arrow(275,146,245,146)
    d.box(175,124,70,44,"K")
    d.line("M175 146 H102")
    d.arrow(102,146,102,66)
    d.save()


if __name__=="__main__":
    dc()
    ac()
    signals()
    systems()
