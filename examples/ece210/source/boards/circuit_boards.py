"""Animated 960 × 480 circuit boards for the first four ECE 210 prelectures."""
from math import atan2, cos, dist, exp, pi, sin
from board import text_font

INK = "#141d28"
RED = "#be352c"
BLUE = "#0668b2"
TEAL = "#067868"
AMBER = "#b15a05"
GRID = "#d9e2eb"
WHITE = "#ffffff"


_font = text_font


def ramp(t, start=0, stop=1):
    return min(1, max(0, (t - start) / (stop - start)))


def mix(a, b, t):
    return a + (b - a) * t


def along(path, fraction):
    lengths = [dist(a, b) for a, b in zip(path, path[1:])]
    d = sum(lengths) * fraction
    for a, b, length in zip(path, path[1:], lengths):
        if d <= length and length:
            return tuple(mix(u, v, d / length) for u, v in zip(a, b))
        d -= length
    return path[-1]


class Board:
    def __init__(self, pen, step, progress):
        self.pen, self.s, self.t = pen, step, progress

    def text(self, x, y, value, color=INK, size=25, anchor="mm", bold=False):
        self.pen.text((x, y), str(value), fill=color, font=_font(size, bold), anchor=anchor)

    def wire(self, *path, color=INK, width=4):
        self.pen.line(path, fill=color, width=width, joint="curve")

    def circle(self, x, y, radius=6, color=INK, fill=None):
        self.pen.ellipse((x-radius, y-radius, x+radius, y+radius), fill=fill or color,
                         outline=color, width=3)

    def arrow(self, start, end, color=BLUE, width=5):
        x, y = end
        theta = atan2(y - start[1], x - start[0])
        self.wire(start, end, color=color, width=width)
        self.pen.polygon([end] + [(x-17*cos(theta+a), y-17*sin(theta+a)) for a in (-.45, .45)], fill=color)

    def flow(self, path, phase, color=BLUE, count=4):
        for i in range(count):
            self.circle(*along(path, (phase + i/count) % 1), 6, color)

    def trace(self, path, t, color=BLUE):
        end = along(path, t)
        segments = [dist(a, b) for a, b in zip(path, path[1:])]
        d = sum(segments) * t
        for a, b, length in zip(path, path[1:], segments):
            self.wire(a, b if d > length else end, color=color, width=6)
            if d <= length:
                break
            d -= length
        self.circle(*end, 9, color, WHITE)

    def resistor(self, a, b, color=INK):
        x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
        def xy(u, v):
            return (x+u, y+v) if a[1] == b[1] else (x+v, y+u)
        zig = [xy(-35+10*i, 12*(-1)**i) for i in range(8)]
        self.wire(a, xy(-40, 0), *zig, xy(40, 0), b, color=color)

    def ground(self, x, y):
        self.wire((x,y), (x,y+14))
        for i in range(3):
            r = 23-i*7
            self.wire((x-r,y+14+i*8), (x+r,y+14+i*8))

    def source(self, x, top, bottom, current=False):
        y = (top+bottom)/2
        self.wire((x,top), (x,bottom))
        self.circle(x,y,35,INK,WHITE)
        if current:
            self.arrow((x,y+21), (x,y-21))
        else:
            self.text(x,y-14,"+",RED,27)
            self.text(x,y+14,"−",INK,27)

    def lamp(self, x, y, brightness):
        self.circle(x, y, 40, INK, (255,255-round(37*brightness),255-round(177*brightness)))
        for d in (-1,1):
            self.wire((x-27,y-d*27),(x+27,y+d*27))
        if brightness > 0:
            for a in [-.55,0,.55,pi-.55,pi,pi+.55]:
                r = 49 + 21*brightness
                self.wire((x+49*cos(a),y+49*sin(a)),(x+r*cos(a),y+r*sin(a)),color=AMBER)

    def capacitor(self, x, y, top, bottom, fraction):
        for k, end, color in [(-1,top,RED),(1,bottom,BLUE)]:
            self.wire((x,end),(x,y+k*10))
            self.wire((x-48,y+k*10),(x+48,y+k*10),width=6)
            for i in range(round(5*fraction)):
                cx, cy = x+19*(i-(round(5*fraction)-1)/2), y+k*29
                self.wire((cx-6,cy),(cx+6,cy),color=color,width=3)
                if k < 0:
                    self.wire((cx,cy-6),(cx,cy+6),color=color,width=3)

    def plot(self, xmax, ymax, xticks, yticks, xlabel, ylabel, xmin=0):
        def point(x,y):
            return 550+372*(x-xmin)/(xmax-xmin), 377-300*y/ymax
        for x in xticks:
            a, b = point(x,0)
            self.wire((a,77),(a,b),color=GRID,width=2)
            self.text(a,b+24,x,INK,21)
        for y in yticks:
            a,b = point(xmin,y)
            self.wire((a,b),(922,b),color=GRID,width=2)
            self.text(a-13,b,y,INK,21,"rm")
        self.wire(point(0,ymax),point(0,0),color=INK,width=3)
        self.wire(point(xmin,0),point(xmax,0),color=INK,width=3)
        self.text(550,37,ylabel,INK,24,"lm",True)
        self.text(920,447,xlabel,INK,23,"rm")
        return point

    def curve(self, point, fn, t, color=BLUE):
        self.wire(*(point(x*t/160,fn(x*t/160)) for x in range(161)),color=color,width=5)

    def meter(self, red_y, black_y, value, x=405):
        self.pen.rounded_rectangle((630,140,915,316),radius=16,fill="#f3f7fa",outline=INK,width=4)
        self.pen.rounded_rectangle((653,163,892,239),radius=6,fill=WHITE,outline=GRID,width=3)
        self.text(772,201,value,INK,40,bold=True)
        for i, (y, color, sign) in enumerate([(red_y,RED,"+"),(black_y,INK,"−")]):
            jack = 690+154*i
            self.text(jack,264,sign,color,25)
            bend = 568-52*i
            path = [(jack,292),(jack,343+i*40),(bend,343+i*40),(bend,y),(x,y)]
            # Keep the probes visually separate even after the leads cross.
            if i and y < red_y:
                self.wire((bend,red_y-9),(bend,red_y+9),color=WHITE,width=15)
            self.wire(*path,color=color,width=5)
            self.circle(jack,292,11,color,WHITE)
            self.circle(x,y,8,color)

    def probes(self):
        s,t = self.s,self.t
        if s==2 and not t:
            s,t=1,1
        self.wire((128,231),(128,98),(405,98),(405,260))
        self.resistor((405,260),(405,387))
        self.wire((405,387),(128,387),(128,262))
        self.lamp(405,179,1)
        self.wire((96,231),(160,231),width=5)
        self.wire((111,262),(145,262),width=7)
        self.text(88,216,"+",RED)
        self.text(88,275,"−")
        self.text(282,179,"Lamp")
        # Keep the two leads fixed. Only the choice of ground changes.
        a, b = "A", "B"
        reading = ""
        if s == 1:
            self.ground(235,387)
            if t >= 1/3:
                a = "A   6 V"
            if t >= 2/3:
                b = "B   2 V"
            if t == 1:
                reading = "4 V"
        elif s == 2:
            self.wire((405,260),(342,260),(342,289))
            self.ground(342,289)
            a, b, reading = "A   4 V" if t == 1 else "A", "B   0 V", "?"
        self.text(330,69,a,RED,27)
        self.text(266,256,b,INK,27)
        self.meter(98,260,reading)

    def load(self):
        s,t=self.s,self.t
        if s == 4 and not t:
            # Keep the original probes and reference until the viewer is
            # asked to swap them.
            s,t=3,1
        self.wire((405,79),(405,287))
        self.pen.rounded_rectangle((337,129,473,239),7,fill=WHITE,outline=INK,width=4)
        self.text(405,184,"Load",INK,29,bold=True)
        self.text(330,78,"A   9 V" if s or t>=.5 else "A",RED,26,"rm")
        self.text(330,287,"B   3 V" if s or t==1 else "B",INK,26,"rm")
        if s == 1 and not t:
            return
        if s == 0:
            if t:
                self.ground(405,399)
                self.text(330,405,"0 V",INK,26,"rm")
                self.meter(79 if t<1 else 287,399,"9 V" if t<1 else "3 V")
            return
        reverse = s == 4
        reading = "−6 V" if reverse else "6 V"
        if (s == 1 and t < 1) or (reverse and t < 2/3):
            reading = ""
        self.meter(287 if reverse else 79,79 if reverse else 287,reading)
        if s > 2 or (s == 2 and t):
            a,b=(251,118) if reverse else (118,251)
            self.arrow((194,a),(194,b))
            if s == 3 or t == 1:
                self.text(164,185,"−2 mA" if reverse else "2 mA",BLUE,28,"rm",True)

    def battery(self):
        s,t=self.s,self.t
        self.wire((260,215),(260,96),(716,96),(716,368),(260,368),(260,249))
        self.wire((208,215),(312,215),width=6)
        self.wire((231,249),(289,249),width=8)
        self.text(188,199,"+",RED,35)
        self.text(188,266,"−",INK,35)
        if s==2 or (s==1 and t>=.6):
            self.text(125,231,"4 V",INK,30,bold=True)
        if s or t:
            self.arrow((478,51),(329,51))
            label = ["Reference current","+0.50 A","−0.50 A"][s if t>=.4 else 0]
            self.text(505,51,label,BLUE,28,"lm",True)
        if s==2 and t:
            self.lamp(716,232,1)
            self.text(837,232,"Lamp")
        else:
            self.pen.rounded_rectangle((644,175,788,289),radius=6,fill=WHITE,outline=INK,width=4)
            self.text(716,232,"Charger" if s and (s==2 or t) else "Device")
        if s and t == 1:
            start,end=(615,295),(355,295)
            if s==2:
                start,end=end,start
            self.arrow(start,end,TEAL)
            self.text(480,330,"Energy",TEAL,25)

    def nodes(self):
        s,t=self.s,self.t
        hot=[(83,144),(218,144),(218,77),(707,77),(707,144)]
        cold=[(83,359),(707,359)]
        self.wire(*hot)
        self.wire(*cold)
        for x,name in [(218,"R₁"),(707,"R₂")]:
            self.resistor((x,144),(x,359))
            self.text(x-48,250,name,INK,27)
        self.trace(hot,t if not s else 1,RED)
        self.text(56,143,"A",RED,31,bold=True)
        self.text(56,358,"B",BLUE,31,bold=True)
        if s:
            self.trace(cold,ramp(t,0,.5) if s==1 else 1,BLUE)
        if s==1 and t==1:
            for x in (218,707):
                self.text(x+36,179,"+",RED,28)
                self.text(x+36,324,"−",BLUE,28)
                self.text(x+70,248,"v",INK,30)
        if s==2:
            self.trace([(707,144),(855,144),(855,359),(707,359)],t,TEAL)
        for x in (218,707):
            if s or t==1:
                self.circle(x,144,7,RED)
            if s:
                self.circle(x,359,7,BLUE)

    def split(self):
        s,t=self.s,self.t
        self.source(91,100,362,True)
        self.wire((91,100),(440,100))
        self.wire((91,362),(440,362))
        self.ground(266,362)
        for i,(x,label,color) in enumerate([(266,"3 kΩ",TEAL),(440,"6 kΩ",AMBER)]):
            self.resistor((x,100),(x,362))
            self.circle(x,100)
            self.circle(x,362)
            if s or t >= .5*(i+1):
                self.text(x-35,231,label,color,24,"rm",True)
            if s >= 2 or s == 1 and t == 1:
                self.arrow((x+56,141),(x+56,206),color)
                value = "i₁" if not i else "i₂"
                if s == 4 and t >= .5*(i+1):
                    value = "2 mA" if not i else "1 mA"
                self.text(x+56,282,value,color,24,bold=True)
        if s>1 or (s==1 and t):
            self.text(110,45,"3 mA",BLUE,26,bold=True)
            self.arrow((151,68),(228,68))
        if s >= 4 or s == 3 and t==1:
            self.text(355,57,"6 V",RED,29,bold=True)
        if s < 2 or (s == 2 and not t) or s == 4:
            return
        self.source(627,100,362,True)
        self.wire((627,100),(830,100))
        self.resistor((830,100),(830,362))
        self.wire((830,362),(627,362))
        self.ground(728,362)
        self.text(728,48,"Equivalent circuit",INK,26,bold=True)
        if s >= 3 or t==1:
            self.text(896,231,"2 kΩ",INK,24)
        if s==3:
            self.text(611,162,"3 mA",BLUE,24,"rm")
            if t>=.5:
                self.text(734,231,"6 V",RED,29,bold=True)

    def superposition(self):
        s,t=self.s,self.t
        if s==1 and not t:
            s,t=0,1
        # Two parallel current sources drive the same resistor in opposite
        # directions. An inactive ideal current source leaves an open branch.
        self.wire((193,100),(767,100))
        self.wire((193,365),(767,365))
        self.resistor((480,100),(480,365),AMBER if s==2 and t==1 else INK)
        self.circle(480,100)
        self.circle(480,365)
        if s or t:
            self.arrow((427,170),(427,290))
            self.text(400,229,"i",BLUE,30)
        for i,x in enumerate([193,767]):
            active = s!=1 or t>=5/6 or (t < .5)==(i==0)
            color = TEAL if i==0 else RED
            if active:
                self.wire((x,100),(x,365))
                self.circle(x,232,35,INK,WHITE)
                top,bottom = (210,254) if i else (254,210)
                self.arrow((x,top),(x,bottom),color)
                measured = s == 2 or (s == 1 and t >= (2/3 if i else 1/3))
                label = ("2 mA" if not i else "1 mA") if measured else ("Source 1" if not i else "Source 2")
                self.text(x+(112 if i else -112),232,label,color,26,bold=True)
            else:
                for y,rail in [(183,100),(282,365)]:
                    self.wire((x,rail),(x,y))
                    self.circle(x,y,7,INK,WHITE)
                self.text(x,232,"Open",INK,23)
        # Reconnect both branches before labeling the combined current.
        if s==1 and t in (1/3, 2/3, 1):
            signed = "+2 mA" if t < .5 else "−1 mA" if t < 1 else "+1 mA"
            self.text(480,46,signed,BLUE,28,bold=True)
        if s==2:
            self.text(480,46,"+1 mA",BLUE,28,bold=True)
            if t:
                self.text(568,232,"1 kΩ",INK,26)
            if t==1:
                self.text(480,421,"1 mW",AMBER,26,bold=True)

    def port(self):
        s,t = self.s,self.t
        # Keep the two terminals fixed. Bring in the graph only after the
        # first current / voltage pair has been worked out.
        x = 108 if s == 2 and t > 0 else 312
        self.source(x,117,366)
        if s or t:
            self.text(x-55,241,"6 V",INK,28,"rm")
        self.resistor((x,117),(x+252,117))
        if s>1 or s==1 and t>=.9:
            self.text(x+126,75,"2 kΩ",INK,27)
        self.wire((x,366),(x+252,366))
        loaded = s>1 or s==1 and t>0
        if loaded:
            self.resistor((x+252,117),(x+252,366),TEAL)
            self.text(x+283,242,"Load",TEAL,25,"lm")
            self.arrow((x+41,155),(x+117,155))
            self.text(x+80,192,"i",BLUE,29)
        for y in (117,366):
            self.circle(x+252,y,8,INK,WHITE)
        self.text(x+212,168,"+",RED,29)
        self.text(x+212,314,"−",INK,29)
        self.text(x+209,241,"6 V" if (not s and t==1) or (s==1 and not t) else "v",TEAL,28,"rm")
        if not s and t>=2/3:
            self.text(x+306,242,"Open",TEAL,25,"lm")
        if s==2 and t>0:
            point=self.plot(3,6,[0,1,2,3],[0,2,4,6],"Current (mA)","Terminal voltage (V)")
            self.curve(point,lambda i:6-2*i,3*t)
            if t>=1/3:
                self.circle(*point(1,4),9,RED)

    def divider(self):
        s,t = self.s,self.t
        original = s<3 or (s==3 and t==0)
        short = s==2 and t>0
        loaded = s>3 or (s==3 and t==1)
        x = 112 if s==5 else 263
        upper,lower = 109,366
        a,b = x+196,x+336
        self.wire((x,lower),(b,lower))
        self.ground(a,lower)
        if short:
            self.wire((x,upper),(x,lower))
            if t < .5:
                self.trace([(x,upper),(x,lower)],2*t,BLUE)
            else:
                self.wire((x,upper),(x,lower),color=BLUE)
        else:
            self.source(x,upper,lower)
            if s or t>=.3:
                self.text(x-52,238,"12 V" if original else "6 V",INK,27,"rm")

        if original or s>3 or t>=.6:
            self.resistor((x,upper),(a,upper))
            if s or t>=.6:
                self.text(x+98,60,"2 kΩ" if original else "1 kΩ",INK,27)
            self.wire((a,upper),(b,upper))
            if original:
                self.resistor((a,upper),(a,lower))
                if s or t>=.6:
                    self.text(a-31,238,"2 kΩ",INK,27,"rm")
                self.circle(a,upper)
            if s==2 and t==1:
                self.wire((x,lower),(b,lower),color=BLUE)
                for k in (x,a):
                    self.circle(k,lower,7,BLUE)
                self.wire((a,upper),(b,upper),color=RED)
                self.circle(a,upper,7,RED)
        if not loaded:
            if s!=3 or t!=.3:
                for y in (upper,lower):
                    self.circle(b,y,8,INK,WHITE)
            if (s==1 and t or s==2 and t==0):
                self.text(b+36,238,"6 V",TEAL,29,"lm",True)
            if (s==1 or not s and t==1):
                self.text(b,161,"+",RED,28)
                self.text(b,314,"−",INK,28)
            return

        self.resistor((b,upper),(b,lower),TEAL)
        self.text(b,60,"1 kΩ" if s<5 else "Load",TEAL,26,"mm",True)
        if s==4 and t:
            self.text(b+36,238,"3 V",TEAL,30,"lm",True)
        if s==5:
            point = self.plot(10,6,[0,1,3,5,7,10],[0,3,6],"Load resistance (kΩ)","Load voltage (V)")
            # Only the horizontal coordinate is swept. No moving counter
            # competes with the curve or the explanation of the limit.
            def v(r):
                return 6*r/(1+r)
            self.curve(point,v,1+9*t)
            self.circle(*point(1,3),9,RED)
            if t==1:
                self.wire(point(0,6),point(10,6),color=TEAL,width=3)

    def sensor(self):
        s,t = self.s,self.t
        if s==1 and not t:
            s,t=0,1
        # Retain the one-volt divider as the question is posed. Insert the
        # amplifier at the first mention, then connect the input and
        # trace the return wire in separate steps.
        buffered = s>=3 or s==2 and t>0
        self.source(127,151,375)
        self.resistor((127,151),(353,151))
        self.wire((127,375),(825,375))
        self.ground(465,375)
        self.text(239,40,"Sensor",INK,27,bold=True)
        if s or t>=.5:
            self.text(55,262,"2 V",INK,27)
        if s or t==1:
            self.text(240,101,"10 kΩ",INK,26)
        if buffered:
            self.pen.polygon([(476,103),(476,289),(640,196)],fill=WHITE,outline=INK,width=4)
            self.text(501,151,"+",RED,30)
            self.text(501,240,"−",INK,30)
            self.wire((640,196),(825,196))
            if s>=3 or t>=.55:
                self.wire((353,151),(476,151))
                self.text(411,109,"2 V" if s>=3 or t==1 else "vᵢ",TEAL,27,bold=True)
            if s>=3:
                feedback=[(690,196),(690,313),(425,313),(425,240),(476,240)]
                if s==3 and 0<t<1:
                    self.trace(feedback,t,TEAL)
                elif s==4 or t==1:
                    self.wire(*feedback,color=TEAL,width=5)
                if s==4 or t:
                    self.circle(690,196,7,TEAL)
        else:
            self.wire((353,151),(825,151))
        if not s:
            for y in (151,375):
                self.circle(825,y,8,INK,WHITE)
            if t:
                self.text(825,260,"2 V",TEAL,29,bold=True)
            return
        self.resistor((825,196 if buffered else 151),(825,375))
        if s>1 or t>=.5:
            self.text(905,278,"10 kΩ",INK,23)
        self.text(825,51,"Meter",INK,25,bold=True)
        if not buffered and (s==2 or t>=.6):
            self.arrow((495,112),(590,112))
            self.text(542,78,"i",BLUE,29)
        if not buffered and (s==2 or t==1):
            self.text(825,99,"1 V",TEAL,30,bold=True)
        if s==4 and t>=.5:
            self.text(825,99,"2 V",TEAL,30,bold=True)
        if s==4 and t==1:
            self.arrow((707,164),(798,164))

    def charge(self, overview=False):
        s,t=self.s,self.t
        if not overview and not t and s in (1,2,5):
            s,t=s-1,1
        # Start with the circuit alone. Keep the capacitor fixed at the
        # switching instant until the text turns to elapsed time.
        second = not overview and s==5
        self.source(107,110,365)
        if overview:
            stepped = s>1 or (s==1 and t>0)
            if s or t:
                self.text(38,235,"5 V" if stepped else "1 V",RED)
        elif s or t==1:
            supply = 8
            self.text(38,235,f"{supply} V",RED)
        if overview:
            self.wire((107,110),(230,110))
        else:
            self.wire((107,110),(151,110),(230,110 if s else 60))
            self.circle(151,110)
            self.circle(230,110)
        self.resistor((230,110),(414,110))
        self.wire((414,365),(107,365))
        self.capacitor(414,239,110,365,0)
        show_values = not overview and (s>2 or s==2 and t==1)
        resistance = "2 kΩ" if second else "1 kΩ" if show_values else "R"
        self.text(323,61,resistance)
        self.text(322,238,"1 µF" if show_values else "C",INK,25,"rm")
        self.text(356,191,"+",RED,27)
        self.text(356,286,"−",INK,27)
        if overview:
            if not s and t<1:
                return
            self.text(321,419,"1 V",BLUE,28,bold=True)
            point=self.plot(1,5,[0],[0,1,5] if stepped else [0,1],"Time","Voltage (V)",xmin=-1)
            self.wire(point(-1,1),point(0,1),color=BLUE,width=5)
            if stepped:
                self.wire(point(0,1),point(0,5),point(t if s==1 else 1,5),color=RED,width=5)
                self.text(899,113,"Source",RED,24,"rm")
            if s==2:
                if t:
                    self.wire(point(0,1),point(0,5),color=AMBER,width=6)
                    self.text(772,195,"Gap",AMBER,24,"lm",True)
                if t==1:
                    self.arrow((278,153),(369,153))
                    self.text(241,153,"iᵣ",BLUE,27)
            self.circle(*point(0,1),8,BLUE)
            return
        if not s and not t:
            return
        if s<2:
            self.text(321,419,"2 V",BLUE,28,bold=True)
            if s == 1 and t==1:
                self.text(320,160,"+   6 V   −",AMBER,26,bold=True)
            return
        point=self.plot(4,8,[0,1,2,3,4],[0,2,4,6,8],"Time (ms)","Capacitor voltage (V)")
        def voltage(time):
            return 8-6*exp(-time)
        self.wire(point(0,8),point(4,8),color=RED)
        # The gap is the single varying quantity while the first curve is drawn.
        if s <= 3:
            elapsed = 0 if s==2 else 4*t
            if elapsed:
                self.curve(point,voltage,elapsed)
            xy=point(elapsed,voltage(elapsed))
            self.wire(xy,point(elapsed,8),color=AMBER,width=5)
            if elapsed==0:
                self.text(575,188,"6 V",AMBER,25,"lm",True)
            self.circle(*xy,8,BLUE)
            return
        self.curve(point,voltage,4)
        if s==4 and not t:
            self.circle(*point(4,voltage(4)),8,BLUE)
            return
        height=voltage(1)
        self.wire(point(1,0),point(1,height),color=BLUE,width=3)
        if s==4 and t==1:
            self.wire(point(1,height),point(1,8),color=AMBER,width=5)
        self.circle(*point(1,height),9,BLUE)
        if second:
            # Hold both one-time-constant markers before following the
            # slower curve toward the common final voltage.
            end=2*ramp(t,.25,.75)+2*ramp(t,.75,1)
            self.curve(point,lambda u:voltage(u/2),end,TEAL)
            if t>=.75:
                self.wire(point(1,height),point(2,height),color=AMBER,width=3)
                self.wire(point(2,height),point(2,0),color=TEAL,width=3)
                self.circle(*point(2,height),9,TEAL)
                self.text(899,259,"1 kΩ",BLUE,23,"rm",True)
                self.text(899,298,"2 kΩ",TEAL,23,"rm",True)
            self.circle(*point(end,voltage(end/2)),9,TEAL)

    def discharge(self):
        s,t=self.s,self.t
        slow = s==2 or s==1 and t>=.25
        # Keep the charging circuit for the opening sentence of the summary.
        if not s and not t:
            self.source(117,104,369)
            self.resistor((117,104),(371,104))
            self.wire((117,369),(371,369))
            self.capacitor(371,235,104,369,0)
            self.text(243,51,"R")
            self.text(285,233,"C")
            return
        self.capacitor(117,235,104,369,0)
        self.text(196,235,"C")
        self.wire((117,104),(195,104),(286,54 if not s and t<=.25 else 104))
        self.circle(195,104)
        self.circle(286,104)
        self.wire((286,104),(371,104))
        self.resistor((371,104),(371,369))
        self.wire((117,369),(371,369))
        self.text(435,235,"2R" if slow else "R")
        if not s and t<=.25:
            return
        point=self.plot(6,4,[0,1,2,3,4,5,6],[0,1,2,3,4],"Time (ms)","Capacitor voltage (V)")
        end=6*ramp(t,.25,1)
        self.curve(point,lambda x:4*exp(-x),6 if s else end)
        if s==2 or s==1 and t:
            self.text(805,119,"R     τ = 1 ms",BLUE,23,bold=True)
        if slow:
            self.curve(point,lambda x:4*exp(-x/2),6 if s==2 else end,TEAL)
            if s==2 or t==1:
                self.text(797,161,"2R     τ = 2 ms",TEAL,23,bold=True)
        if s==2 and t:
            height=4/exp(1)
            self.wire(point(0,height),point(2,height),color=AMBER,width=3)
            for x,color,start in [(1,BLUE,.65),(2,TEAL,1)]:
                if t>=start:
                    self.wire(point(x,0),point(x,height),color=color,width=4)
                    self.circle(*point(x,height),8,color)
        elif s==0:
            self.circle(*point(end,4*exp(-end)),8,BLUE)
        elif slow:
            self.circle(*point(end,4*exp(-end/2)),8,TEAL)


def draw(pen, key, step, progress):
    """Draw one board stage into the supplied white image."""
    board = Board(pen,step,progress)
    return {
        "u01-overview":board.probes,"u01":board.load,"u01-summary":board.battery,
        "u02-overview":board.nodes,"u02":board.split,"u02-summary":board.superposition,
        "u03-overview":board.port,"u03":board.divider,"u03-summary":board.sensor,
        "u04-overview":lambda:board.charge(True),"u04":board.charge,"u04-summary":board.discharge,
    }[key]()
