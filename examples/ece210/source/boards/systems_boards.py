"""Animated boards for sampling, bilateral Laplace transforms and feedback."""
from math import ceil, cos, exp, hypot, pi, sin
from board import text_font

INK = "#171f29"
BLUE = "#005db0"
RED = "#b6331b"
GREEN = "#00795c"
GRAY = "#6d7780"
PALE = "#d5dfe8"
SKY = "#d9effd"
MINT = "#d8f3ea"
ROSE = "#fce0d9"


font = text_font


def text(p, x, y, s, color=INK, size=25, bold=False, anchor="mm"):
    p.text((x, y), str(s), fill=color, anchor=anchor, font=font(size, bold))


def line(p, a, b, color=INK, w=3):
    p.line((a, b), fill=color, width=w)


def arrow(p, a, b, color=INK, w=3):
    dx, dy = b[0]-a[0], b[1]-a[1]
    d = hypot(dx, dy)
    if d < 3:
        return
    u, v = dx/d, dy/d
    x, y = b[0]-13*u, b[1]-13*v
    line(p, a, (x+4*u, y+4*v), color, w)
    p.polygon([b, (x-6*v, y+6*u), (x+6*v, y-6*u)], color)


def dashed(p, x, y, x2, y2, color=GRAY, w=2):
    n = max(1, ceil(hypot(x2-x, y2-y)/14))
    for i in range(n):
        line(p, (x+(x2-x)*i/n, y+(y2-y)*i/n),
             (x+(x2-x)*(i+.6)/n, y+(y2-y)*(i+.6)/n), color, w)


def dot(p, x, y, color=RED, r=8):
    p.ellipse((x-r, y-r, x+r, y+r), color, "white", 2)


def pole(p, x, y, color=RED, r=12):
    line(p, (x-r, y-r), (x+r, y+r), color, 6)
    line(p, (x-r, y+r), (x+r, y-r), color, 6)


def xtick(p, x, y, label):
    line(p, (x,y-5), (x,y+5), INK, 2)
    text(p, x,y+25,label, size=22)


def ytick(p, x, y, label):
    line(p, (x-5,y), (x+5,y), INK, 2)
    text(p, x-14,y,label,size=22,anchor="rm")


def curve(p, func, t, color=BLUE, mark=True, shade=None):
    # Parameterized curves always track a fixed point on the underlying function.
    coords = [func(t*i/420) for i in range(421)]
    if shade:
        y, fill = shade
        p.polygon([(coords[0][0], y), *coords, (coords[-1][0], y)], fill)
    p.line(coords, fill=color, width=5, joint="curve")
    if mark:
        dot(p, *coords[-1], color)


def impulse(p, step, t):
    if step == 2:
        # Give the learner the jump, leaving its signed weight for the question.
        arrow(p, (106,365),(861,365))
        arrow(p, (145,392),(145,64))
        text(p, 145,35,"Amplitude")
        text(p, 840,400,"t (s)")
        line(p,(146,114),(472,114),BLUE,5)
        dashed(p,472,114,472,276,BLUE)
        line(p,(472,276),(813,276),BLUE,5)
        text(p,302,78,"Initial",BLUE,28)
        text(p,643,239,"Final",BLUE,28)
        if t:
            arrow(p,(436,114),(436,276),RED,5)
        return

    # Keep the location fixed while multiplication changes only the weight.
    product = step == 1 and t == 1
    text(p, 260,43,"Product" if product else "Unit impulse",RED,28,True)
    text(p, 101,43,"Weight")
    arrow(p, (78,366),(419,366))
    arrow(p, (101,380),(101,86))
    xtick(p,251,366,1)
    text(p, 403,405,"t (s)",size=22)
    y = 150 if product else 258
    arrow(p,(251,366),(251,y),RED,5)
    text(p,251,y-33,"2" if product else "1",RED,29,True)
    if not step and not t:
        return
    text(p, 707,43,"Multiplier",BLUE,28,True)
    text(p, 559,43,"q(t)")
    arrow(p, (536,366),(899,366))
    arrow(p, (559,380),(559,86))
    xtick(p,709,366,1)
    ytick(p,559,258,1)
    ytick(p,559,150,2)
    text(p, 871,405,"t (s)",size=22)
    curve(p,lambda u: (559+150*u,258-108*u*u),1.23,mark=False)
    if step and t:
        dashed(p,709,150,709,366,RED)
        dashed(p,559,150,709,150,RED)
        dot(p,709,150)


def phase(p,step,t):
    # Trace one phase increment at a time. The two projections coincide.
    x,y,r=788,226,96
    p.ellipse((x-r,y-r,x+r,y+r),outline=PALE,width=3)
    line(p,(x-110,y),(x+110,y),INK,2)
    line(p,(x,y-110),(x,y+110),INK,2)

    def pos(turns):
        return x+r*cos(2*pi*turns),y-r*sin(2*pi*turns)

    def arc(turns, color):
        curve(p,lambda u:pos(u*turns),1,color,False)
        arrow(p,(x,y),pos(turns),color,4)

    text(p,x,34,"One interval",INK,24,True)
    text(p,x,79,"sin θ",size=22)
    text(p,948,y+29,"cos θ",size=22,anchor="rm")
    if step<=2:
        arc(.7*(t if step==1 else 1),GRAY)
        if step>1 or t:
            text(p,x,388,"+0.7 cycle",GRAY,25,True)
    if step>=2:
        arc(-.3*(t if step==2 else 1),BLUE)
        if t or step>2:
            text(p,x,426,"−0.3 cycle",BLUE,25,True)
    if step==3:
        arc(.3*min(1,t*2),GREEN)
        if t>=.5:
            dashed(p,*pos(.3),*pos(-.3),RED,3)
            dot(p,pos(.3)[0],y)
            text(p,x,388,"+0.3 cycle",GREEN,25,True)


def alias(p, step, t):
    # Eleven samples spanning 1 ms. Don't name the alias before computing it.
    def wave(f,u):
        return 62+568*u,231-123*cos(2*pi*f*u)

    if step==0 and t<.5:
        arrow(p,(25,330),(658,330))
        arrow(p,(28,335),(28,77))
        text(p,28,45,"Weight",anchor="lm")
        text(p,346,404,"Time (ms)",size=24)
        for i in range(11):
            x=wave(7,i/10)[0]
            arrow(p,(x,330),(x,125),RED,4)
        if t:
            for i in range(0,11,2):
                xtick(p,wave(7,i/10)[0],330,f"{i/10:.1f}")
        return

    reconstructed = step==4 and t==1
    text(p,20,45,"Amplitude",anchor="lm")
    if not reconstructed:
        line(p,(212,45),(249,45),GRAY,5)
        text(p,308,45,"7 kHz",GRAY,27,True)
    if step==4 and t>=.5:
        line(p,(427,45),(464,45),BLUE,5)
        text(p,523,45,"3 kHz",BLUE,27,True)
    for i in range(11):
        x=wave(7,i/10)[0]
        if i%2==0:
            text(p,x,394,f"{i/10:.1f}",size=21)
    text(p,346,437,"Time (ms)",size=24)
    arrow(p,(54,231),(658,231))
    arrow(p,(62,366),(62,76))
    for v in (-1,0,1):
        ytick(p,62,231-123*v,str(v).replace("-","−"))
    if not reconstructed:
        curve(p,lambda u:wave(7,u),1,GRAY,False)
    if step==4 or (step==3 and t>.5):
        curve(p,lambda u:wave(3,u),2*t-1 if step==3 else 1,BLUE,False)
    for i in range(11):
        if step or (.5<t and i<=10*(2*t-1)):
            dot(p,*wave(7,i/10),INK,8)
    if step in (1,2,3):
        phase(p,step,t)


def spectra(p, step, t):
    # Use the same frequency scale throughout, so the gap is directly visible.
    if step==1 and not t:
        step,t=0,1
    x=lambda f: 346+26*f
    y=313

    def band(center, h, fill=SKY, stroke=BLUE):
        points=[(x(center-2),y),(x(center),y-h),(x(center+2),y)]
        p.polygon(points,fill)
        p.line(points,fill=stroke,width=4)

    if not step:
        if t:
            band(0,208)
    else:
        for i in (-8,8):
            band(i,104)
    if step==2 and t>=.5:
        band(16,104,MINT,GREEN)
        text(p,x(16),159,"Copy",GREEN,25,True)
        text(p,x(9),71,"Sampled at 24 kHz",GREEN,26,True)
    arrow(p,(42,y),(896,y))
    arrow(p,(x(0),y+9),(x(0),72))
    text(p,x(0),39,"Magnitude")
    xtick(p,x(0),y,0)
    text(p,853,370,"f (kHz)",size=23)
    if step==0:
        if t:
            for i in (-2,2):
                xtick(p,x(i),y,str(i).replace("-","−"))
        return
    for i in (-8,8):
        xtick(p,x(i),y,str(i).replace("-","−"))
    if step==2 or t>=.75:
        xtick(p,x(10),y,10)
        dot(p,x(10),y)
    if step==2 or t==1:
        xtick(p,x(-10),y,"−10")
        dot(p,x(-10),y)
    if step==2 and t>=.5:
        xtick(p,x(14),y,14)
        dot(p,x(14),y)
        if t==1:
            line(p,(x(10),254),(x(14),254),RED)
            for i in (10,14):
                line(p,(x(i),247),(x(i),261),RED)
            text(p,x(12),224,"4 kHz",RED,24,True)


def weighting(p,step,t):
    left = step==3
    origin,sgn=(785,-1) if left else (161,1)
    x=lambda u: origin+sgn*626*u
    def tail(u):
        return x(u),369-240*exp(-6*u)

    if step==2 and t>=.5:
        if t==1:
            p.rectangle((origin,129,x(1),369),ROSE)
        curve(p,tail,1,GRAY,False)
        line(p,(origin,129),(x(1),129),RED,5)
        text(p,519,94,"Weighted signal",RED,25,True)
    else:
        curve(p,tail,t if not step else 1,BLUE,False)
    arrow(p,(78,369),(880,369))
    text(p,917,369,"t (s)")
    arrow(p,(origin,378),(origin,83))
    text(p,origin,50,"Amplitude")
    for i in range(4):
        xtick(p,x(i/3),369,str(i*sgn).replace('-','−'))
    ytick(p,origin,129,1)
    line(p,(origin,369),(origin-sgn*70,369),BLUE,5)
    if left:
        arrow(p,(539,219),(539-303*t,219),RED,4)


def single_pole(p,step,t):
    # The condition selects a half-plane. Only then trace its time response.
    right = step in (1,2)
    text(p,229,40,"s-plane",INK,27,True)
    if step and (step not in (1,3) or t):
        if right:
            p.rectangle((186,85,435,390),MINT)
        else:
            p.rectangle((33,85,184,390),ROSE)
    if step or t==1:
        dashed(p,185,85,185,390)
    arrow(p,(25,237),(454,237))
    arrow(p,(309,394),(309,65))
    text(p,343,68,"jω")
    text(p,440,266,"σ")
    text(p,328,265,"0")
    if step or t>=.5:
        text(p,160,269,"−2")
        pole(p,185,237)
    if not step:
        return
    if (step==2 and t) or (step==3 and t>=.5) or step==4:
        color=GREEN if right else RED
        line(p,(309,84),(309,391),color,5)
        if not right or t==1:
            text(p,232,435,"Axis included" if right else "Axis excluded",color,24,True)
    if step in (1,3) and t<=.5:
        return

    d=2*t-1 if step in (1,3) else 1
    x0,y0=(555,351) if right else (862,139)
    text(p,x0,48,"h(t)",BLUE,27,True)
    if right:
        curve(p,lambda u:(x0+342*u,y0-230*exp(-5*u)),d,BLUE,False,(y0,SKY))
        ytick(p,x0,y0-230,1)
    else:
        shade=(y0,ROSE) if step==4 and t==1 else None
        curve(p,lambda u:(x0-321*u,y0+31*exp(2*u)),d,BLUE,False,shade)
        text(p,x0+10,y0+34,"−1",BLUE,22,anchor="lm")
        if step==4 and t:
            arrow(p,(726,320),(615,320),RED,4)
    arrow(p,(500,y0),(917,y0))
    arrow(p,(x0,387),(x0,83))
    line(p,(x0,y0),(x0-51 if right else x0+37,y0),BLUE,4)
    text(p,918,y0+32 if right else y0-26,"t (s)")
    text(p,x0+20 if right else x0-20,y0+21 if right else y0-22,"0",size=22)


def strip(p,step,t):
    if step==3:
        # At zero minus an impulse at the origin is inside the integral.
        arrow(p,(155,317),(155,112))
        text(p,155,79,"Weight")
        if t:
            p.rectangle((330,103,847,306),MINT)
            arrow(p,(330,306),(330,128),BLUE,5)
            text(p,330,90,"Impulse",BLUE,26,True)
        arrow(p,(99,306),(872,306))
        xtick(p,330,306,0)
        text(p,874,338,"t (s)")
        return

    x=lambda a:601+88*a
    if step==1 and t:
        p.rectangle((x(-4)+1,83,x(1)-1,369),MINT)
    if step==2 and t:
        p.rectangle((x(1)+1,83,x(3.6),369),ROSE)
    if step or t==1:
        for a in (-4,1):
            dashed(p,x(a),82,x(a),370)
    arrow(p,(58,226),(938,226))
    arrow(p,(601,382),(601,43))
    text(p,635,48,"jω")
    text(p,922,259,"σ")
    if step or t>=.5:
        for a in [-4,1]:
            pole(p,x(a),226)
            text(p,x(a)+(-23 if a<0 else 23),262,"−4" if a<0 else "+1",size=23)
    text(p,621,255,"0",size=22)
    if (step==1 and t) or (step==2 and t==1):
        c=GREEN if step==1 else RED
        line(p,(601,81),(601,368),c,5)
        if t==1:
            text(p,480,428,"Imaginary axis inside" if step==1 else "Imaginary axis outside",c,27,True)


def switch(p,step,t):
    # Circuit at left, capacitor voltage at right.
    discharge=step==2
    line(p,(89,143),(161,143))
    line(p,(241,143),(270,143))
    p.line([(270+12*i,143+[0,-14,14,-14,14,-14,14,0][i]) for i in range(8)],INK,4)
    p.line([(354,143),(402,143),(402,246)],INK,4)
    p.line([(402,279),(402,354),(89,354)],INK,4)
    for y in [246,279]:
        line(p,(366,y),(438,y),BLUE,6)
    text(p,312,96,"R")
    text(p,344,263,"C",BLUE)
    dot(p,161,143,INK,6)
    dot(p,241,143,INK,6)
    a=pi/5 if not step and t<.5 else 0
    line(p,(161,143),(161+80*cos(a),143-80*sin(a)),RED,5)
    line(p,(89,143),(89,354))
    if not discharge:
        p.ellipse((52,209,126,283),"white",INK,4)
        text(p,89,228,"+",size=26)
        text(p,89,263,"−",size=26)
        if step==1 and t==1:
            text(p,165,244,"9 V")
    if not step and t<1:
        if t:
            text(p,510,263,"3 V",BLUE,28,True)
        return
    x=lambda u:539+355*u
    y=lambda v:374-31*v
    arrow(p,(534,374),(924,374))
    arrow(p,(539,385),(539,55))
    text(p,565,39,"v (V)")
    text(p,912,424,"t (s)")
    initial=8 if discharge else 3
    for v in ([0,4,8] if discharge else [0,3,6,9]):
        ytick(p,539,y(v),v)
    for v in [0,.5,1,1.5,2]:
        xtick(p,x(v/2),374,v)
    if discharge:
        # Stop at one second. The learner predicts the next voltage.
        if t==1:
            dashed(p,539,y(4),x(.5),y(4))
            dashed(p,x(.5),y(4),x(.5),374)
        curve(p,lambda u: (x(u/2),y(8*2**(-u))),t)
    elif step:
        if t==1:
            dashed(p,539,y(9),891,y(9),GRAY)
        curve(p,lambda u:(x(u),y(9-6*exp(-4*u))),min(t/.8,1),mark=False)
    dot(p,539,y(initial),BLUE)


def loop(p, closed, sign, gain, plant):
    y=113
    arrow(p,(23,y),(111,y))
    text(p,55,79,"R")
    p.ellipse((111,86,165,140),"white",INK,3)
    text(p,138,y,"Σ",INK,26,True)
    text(p,99,91,"+",size=23)
    arrow(p,(165,y),(249,y))
    text(p,201,78,"E")
    p.rectangle((249,71,386,155),"white",INK,3)
    text(p,317,112,plant,INK,24)
    arrow(p,(386,y),(502,y))
    text(p,468,76,"Y",BLUE,26,True)
    if closed:
        dot(p,421,y,INK,6)
        p.line([(421,y),(421,230),(138,230)],RED,4)
        if gain!=1:
            p.rectangle((254,202,340,258),"white",RED,3)
            text(p,297,230,str(gain),RED,25,True)
        arrow(p,(138,230),(138,141),RED,4)
        text(p,105,159,sign,RED,28,True)


def negative(p,step,t):
    loop(p,step>1 or (step==1 and t>0),"−",1,"G" if step==0 and not t else "4 / (s + 2)")
    if step==0:
        if t>=2/3:
            text(p,260,314,"Pole at −2",BLUE,28,True)
        if t==1:
            text(p,260,379,"τ = 0.5 s")
        return
    if step==1:
        return
    if step==2:
        # Rearrange the two sides of the equation before moving the pole.
        if t>=.25:
            text(p,714,126,"(s + 2) Y = 4 R − 4 Y",INK,28)
        if t>=.5:
            text(p,714,206,"(s + 6) Y = 4 R",BLUE,28)
        if t>.5:
            x=lambda v:714+78*v
            arrow(p,(114,339),(780,339))
            for v in [-6,-2,0]:
                xtick(p,x(v),339,str(v).replace("-","−"))
            pole(p,x(-2),339,PALE)
            pole(p,x(-2-4*(2*t-1)),339,BLUE)
            text(p,801,339,"σ (s⁻¹)",anchor="lm")
        return
    if step==3 and not t:
        return

    x=lambda u:615+295*u
    y=lambda v:378-273*v
    arrow(p,(568,378),(938,378))
    arrow(p,(615,390),(615,60))
    text(p,615,30,"Amplitude")
    text(p,916,436,"t (s)")
    for u in [0,.5,1]:
        xtick(p,x(u),378,f"{u}")
    ytick(p,615,y(1),1)
    line(p,(615,378),(615,105),GREEN,5)
    line(p,(615,105),(x(1),105),GREEN,5)
    text(p,780,71,"Reference r(t)",GREEN)
    if step==3 and t<.5:
        return
    ytick(p,615,y(2/3),"2/3")
    dashed(p,615,y(2/3),910,y(2/3),BLUE)
    response=lambda u:2/3*(1-exp(-6*u))
    if step==4 or t>.5:
        curve(p,lambda u:(x(u),y(response(u))),2*t-1 if step==3 else 1,BLUE,False)
        text(p,820,155,"Output y(t)",BLUE,24,True)
    if step==4 and t:
        a=1/6
        b=y(response(a))
        dashed(p,x(a),b,x(a),378)
        xtick(p,x(a),378,"1/6")
        dot(p,x(a),b,BLUE)
        if t==1:
            text(p,767,285,"0.42",BLUE,25,True)
            line(p,(722,277),(x(a)+10,b+1),BLUE,2)


def compare(p,step,t):
    sign=["±","−","+"][step]
    loop(p,step>0 or t==1,sign,3,"G" if not step and not t else "1 / (s + 2)")
    if not step and t<.5:
        return
    rate=[-2,-5,1][step]
    c=[GRAY,BLUE,RED][step]
    x=lambda s:396+s*62
    arrow(p,(36,342),(504,342))
    text(p,508,308,"σ (s⁻¹)",anchor="rm")
    marks = [-2,0]
    if step>0 and t>=.5:
        marks.append(rate)
    for v in marks:
        xtick(p,x(v),342,("+" if v==1 else "")+str(v).replace("-","−"))
    pole(p,x(-2),342,GRAY)
    if step and t:
        pole(p,x(-2+(rate+2)*min(2*t,1)),342,c)
    if not step or t<=.5:
        return
    text(p,555,56,"Impulse response",anchor="lm")
    arrow(p,(562,378),(928,378))
    arrow(p,(602,387),(602,91))
    text(p,913,444,"t (s)")
    for i in (0,.5,1):
        xtick(p,602+290*i,378,i)
    for i in (1,2):
        ytick(p,602,378-94*i,i)
    curve(p,lambda u:(602+290*u,378-94*exp(-2*u)),1,GRAY,False)
    curve(p,lambda u:(602+290*u,378-94*exp(rate*u)),2*t-1,c,False)
    line(p,(633,107),(672,107),GRAY,4)
    text(p,688,107,"Plant",GRAY,22,anchor="lm")
    line(p,(633,145),(672,145),c,4)
    text(p,688,145,"Closed loop",c,22,anchor="lm")


BOARDS = {
    'u12-overview': impulse, 'u12': alias, 'u12-summary': spectra,
    'u13-overview': weighting, 'u13': single_pole, 'u13-summary': strip,
    'u14-overview': switch, 'u14': negative, 'u14-summary': compare,
}


def draw(pen,key,step,progress):
    BOARDS[key](pen, step, min(1.0,max(0.0,progress)))
