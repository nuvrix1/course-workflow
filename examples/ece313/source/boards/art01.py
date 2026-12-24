"""Motion for sample spaces, set membership, combinatorics and moment regions."""
from itertools import combinations
from board import *


def ramp(x):
    x = max(0., min(x, 1.))
    return x*x*(3-2*x)


def lamp(b, x, y, active, radius=22):
    b.dot(x, y, radius, gold if active else grey)
    b.dot(x, y, radius-4, '#ffd897' if active else 'white')
    if active:
        for a in range(0, 360, 45):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
            b.line([(x+(radius+4)*u, y+(radius+4)*v),
                    (x+(radius+10)*u, y+(radius+10)*v)], gold, 3)


def lamps(b, k, t):
    txt = b.text
    txt(276, 125, 'Left', 26, grey)
    txt(411, 125, 'Right', 26, grey)
    txt(610, 125, 'Display', 26, grey)
    if k > 1:
        txt(126, 125, 'Pattern', 26, grey)
    if k >= 3:
        txt(792, 125, 'Chance', 26, grey)
    for i in range(4):
        y = 185+73*i
        marked = k and i in (1, 2) and (k != 1 or t > .15*(i+1))
        if marked:
            b.rect(60, y-34, 811, 68, mint)
        if k > 1 and (k != 2 or t > i*.22):
            txt(126, y, format(i, '02b'), 30, ink, True)
        if k or t > i*.15:
            lamp(b, 276, y, i//2)
            lamp(b, 411, y, i%2)
            b.rect(565, y-26, 90, 52, ink)
            txt(610, y, i//2 + i%2, 33, 'white', True)
        if k >= 3 and (k > 3 or t > i*.2):
            val = ('7/10' if not i else '1/10') if k == 4 and t > .24 else '1/4'
            txt(792, y, val, 29, teal if marked else ink, True)


def alarm(b, k, t):
    txt = b.text
    cols = (290, 453, 616, 779)
    name = ('', 'At least one sounds', 'Exactly one sounds',
            'At least one silent', 'E and its complement')
    shaded = ((), (1, 2, 3), (1, 2), (0, 1, 2), (1, 2))
    for y, label in ((211, 'A'), (286, 'B')):
        txt(160, y, label, 32, ink, True)
    for i, x in enumerate(cols):
        txt(x, 131, format(i, '02b'), 28, grey, True)
        active = k and i in shaded[k] and t >= .17*i
        color = mint if active else peach if k == 4 and i in (0, 3) else light
        b.rect(x-78, 163, 156, 173, color)
        for j, bit in enumerate([i//2, i%2]):
            if k or t >= .18*i:
                txt(x, 211+j*75, 'Sound' if bit else 'Silent', 29,
                    blue if bit else grey, bool(bit))
        if k==1 and i==3 and t > .5:
            b.rect(x-75, 163, 150, 173, None, gold)
        if k==4 and t > .5:
            txt(x, 368, 'E' if active else 'outside E', 24, teal if active else gold, True)
    if k and t > .55:
        txt(490, 411 if k==4 else 390, name[k], 27, teal, True)


def strip(b, x, y, pair, mode=0, size=40):
    for i in range(4):
        a = x + size*i
        selected = i in pair
        color = teal if mode else ('#b03930' if i == pair[0] else blue)
        b.dot(a, y, size*.38, color if selected else grey)
        if not selected:
            b.dot(a, y, size*.3, 'white')
        elif not mode:
            b.text(a, y, 'R' if i == pair[0] else 'B', max(20,int(size*.55)), 'white', True)


def panel(b, k, t):
    txt = b.text
    if k == 0:
        for i in range(4):
            x = 244 + i*157
            txt(x, 167, i+1, 27, grey)
            b.dot(x, 277, 46, grey)
            b.dot(x, 277, 40, 'white')
        f = ramp((t-.25)/.65)
        for i, c in enumerate(('#b03930',blue)):
            x = 244+314*(f if i==0 else 1-f)
            y = 277 + (-1 if i else 1)*74*math.sin(math.pi*f)
            b.dot(x, y, 39, c)
            txt(x, y, 'RB'[i], 33, 'white', True)
        txt(480, 414, 'Distinct plugs', 27, ink)
    elif k == 1:
        for red in range(4):
            x = 89+208*red
            txt(x+76, 141, f'Red in {red+1}', 25, ink, True)
            for j, bl in enumerate([i for i in range(4) if i!=red]):
                if t >= (3*red+j)/13:
                    strip(b, x+13, 209+91*j, (red,bl), size=42)
    elif k == 2:
        for j, (a,c) in enumerate(combinations(range(4),2)):
            x = 124 + j%2 * 381
            y = 153 + j//2 * 111
            if t > .10+j*.12:
                strip(b, x+55, y, (a,c), 1, 67)
            else:
                strip(b, x, y, (a,c), size=35)
                strip(b, x+187, y, (c,a), size=35)
    elif k == 3:
        txt(480, 125, 'Same selection, different orders', 27, ink, True)
        for j, order in enumerate(('ACBD','CABD','ACDB','CADB')):
            if j > 4*t:
                continue
            y = 192 + 59*j
            for i, ch in enumerate(order):
                x = 350+86*i
                b.rect(x-37, y-25, 74, 50, mint if i < 2 else pale)
                txt(x, y, ch, 28, teal if i < 2 else blue, True)
        txt(394, 418, 'Chosen', 25, teal)
        txt(566, 418, 'Other', 25, blue)
    else:
        for i in range(16):
            if i <= t*16:
                x = 138 + 191*(i%4)
                y = 157 + 77*(i//4)
                strip(b, x, y, [j for j, val in enumerate(format(i,'04b')) if val=='1'], 1, 42)


def grid(b, x, y, side, a=None, c=None, color=mint):
    if a and c:
        b.rect(x+a[0]*side,y+c[0]*side,(a[1]-a[0])*side,(c[1]-c[0])*side,color)
    for j in range(4):
        b.line([(x+j*side,y),(x+j*side,y+2*side)], grey, 2)
    for j in range(3):
        b.line([(x,y+j*side),(x+3*side,y+j*side)], grey, 2)


def window(b, k, t):
    txt = b.text
    vertical = list(combinations(range(4),2))
    horizontal = list(combinations(range(3),2))
    if k <= 1:
        x, y, step = 287, 140, 128
        side = horizontal[min(2,int(3*t))] if k else None
        grid(b,x,y,step,(0,2),side)
        for i in (0,2):
            length = 2*step*(ramp(t*3-i*.5) if not k else 1)
            b.line([(x+i*step,y),(x+i*step,y+length)],blue,6)
        if side:
            for i in side:
                b.line([(x,y+i*step),(x+3*step,y+i*step)],gold,6)
    elif k == 2:
        for i, v in enumerate(vertical):
            for j, h in enumerate(horizontal):
                x,y = 75+140*i,123+108*j
                grid(b,x,y,36,v,h,pale if (i+6*j)<=t*18 else 'white')
    elif k == 3:
        for j in range(8):
            x,y = 109+198*(j%4),137+160*(j//4)
            size = 1 if j<6 else 2
            a,c = (j%3,j//3) if j<6 else (j-6,0)
            grid(b,x,y,49,(a,a+size),(c,c+size),
                 (mint if size==1 else peach) if j<=t*8 else 'white')
    else:
        for i,v in enumerate(vertical):
            for j,h in enumerate(horizontal):
                x,y = 75+140*i,123+108*j
                square = v[1]-v[0] == h[1]-h[0]
                grid(b,x,y,36,v,h,mint if square and i+6*j <= t*18 else light)


def shift(b, k, t):
    txt = b.text
    if k <= 3:
        labels = ['Left','Stay','Right']
        for j,x in enumerate([215,480,745]):
            txt(x, 128, labels[j], 28, ink, True)
            b.line([(x-106,202),(x+106,202)],grey,3)
            for u in (-1,0,1):
                b.line([(x+89*u,191),(x+89*u,213)],grey,3)
            b.dot(x+89*(j-1)*(ramp(t) if k==0 else 1),202,14, teal if j!=1 else blue)
            txt(x, 267, ['−2','0','+2'][j] if k < 2 or k==3 or t < .35 else ['4','0','4'][j], 34, ink, True)
            height = (1,2,1)[j]*36
            if k > 0 and k < 3:
                b.rect(x-68, 379-height, 136, height, mint if j!=1 else pale)
                txt(x, 410, ['1/4','1/2','1/4'][j], 27, teal if j!=1 else blue, True)
            elif k==3:
                txt(x, 369, ['l','1 − l − r','r'][j], 32, teal, True)
            else:
                for i in range((1,2,1)[j]):
                    b.dot(x+(i-.5)*44 if j==1 else x,358,18,teal if j!=1 else blue)
    else:
        changed = ramp(t) if k==5 else 0
        def point(m,s):
            return 480+145*m,386-56*(s-changed*m*m)
        xs = np.linspace(-2, 2, 81)
        upper = [point(m,4) for m in xs]
        lower = [point(m,2*abs(m)) for m in xs]
        b.d.polygon(upper+lower[::-1],fill=mint)
        b.line(upper,teal,5)
        b.line(lower,blue,5)
        b.line([(159,386),(813,386)], ink, 3)
        b.line([(480,395),(480,145)],ink,3)
        for j in range(-2,3):
            txt(480+145*j,419,j,23,grey)
        txt(843,389,'μ',28,ink,True)
        txt(480,115,'Second moment' if k == 4 else 'Variance',25,ink,True)
        txt(455,179,4,24,ink)
        m = -2+3*ramp(t) if k==4 else 1
        bottom, top = point(m,2*abs(m)), point(m,4)
        b.line([bottom,top],gold,6)
        for x,y in (bottom,top):
            b.dot(x,y,7,gold)


def draw(b,art,t):
    kind, stage = art.split()
    {"lamps":lamps, "alarm":alarm, "panel":panel, "window":window,
     "shift":shift}[kind](b,int(stage),t)
