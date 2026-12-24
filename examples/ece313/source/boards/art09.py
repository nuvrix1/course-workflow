from board import *


def sum_picture(b,k,t):
    """Compare strips in the input square, then project along x."""
    L,T,R,D=b.line,b.text,b.rect,b.dot
    def square(x,y,n,s,band=False,ordered=False):
        pos=lambda a,c:(round(x+n*a),round(y-n*c))
        R(x,y-n,n,n,light,grey)
        if ordered:
            b.d.polygon([pos(0,0),pos(0,1),pos(1,1)],pale)
            L([pos(0,0),pos(1,1)],blue)
        a=max(0,s-1)
        z=min(1,s) if not ordered else s/2
        if band:
            lo=s-.045
            hi=s+.045
            pts=[(max(0,lo-1),min(1,lo)),(min(1,lo),max(0,lo-1))]
            if lo<1<hi:pts.append((1,0))
            pts.extend([(min(1,hi),max(0,hi-1)),(max(0,hi-1),min(1,hi))])
            if lo<1<hi:pts.append((0,1))
            b.d.polygon([pos(*v) for v in pts],mint)
        L([(x,y-n-8),(x,y),(x+n+10,y)])
        T(x-22,y-n,'1',21)
        T(x+n,y+23,'1',21)
        T(x-18,y+21,'0',21)
        T(x-34,y-n/2,'y',24,ink,True)
        T(x+n/2,y+23,'x',24,ink,True)
        L([pos(a,s-a),pos(z,s-z)],teal,4 if band else 7)
        if k:
            for v in [a,z]:
                L([pos(v,s-v),pos(v,0)],grey,2)
                D(*pos(v,s-v),6,teal)
            L([pos(a,0),pos(z,0)],gold,7)
    if k==0 or k==1 and t<.5:
        s=.15+1.65*t if k==0 else 1.8
        for i,x in enumerate((144,571)):
            v=min(1,s) if not i else max(1,s)
            square(x,399,251,v,True)
            T(x+126,109,f'Total = {v:.2f}',25,ink,True)
        return
    s=1.37 if k in (1,2) else 1.8
    square(112,401,265,s,k<=2,k>=7)
    T(664,119,'Allowed x   •   s = 1.8' if 3<=k<=5 else f'Total = {s:g}',26,ink,True)
    if k<=2:
        T(658,212,'Pairs on the line',25,teal,True)
        T(658,289,'Width along x',25,gold,True)
        return
    if k in (3,4,5):
        # Align both restrictions on the same number line. Leave the
        # intersection for the student until the next step.
        pos=lambda v: round(477+210*v)
        for j,(text,color,a,z) in enumerate([('First delay',blue,0,1),('Second delay',teal,.8,1.8),
                                            ('Both',gold,.8,1)]):
            if j>k-3:break
            y=195+j*99
            T(663,y-32,text,23,color,True)
            L([(pos(0),y),(pos(1.8),y)],light,4)
            L([(pos(a),y),(pos(z),y)],color,6)
            for v in (a,z):
                D(pos(v),y,6,color)
                T(pos(v),y+22,f'{v:g}',20)
        if k==4:T(664,390,'Common interval?',25,ink,True)
    else:
        T(666,211,'Ordered times' if k>=7 else 'Independent delays',26,ink,True)
        T(666,270,'0.8 < x < 0.9' if k>=7 else '0.8 ≤ x ≤ 1',27,gold,True)
        if k!=7:T(666,337,'Height   2' if k>=7 else 'Height   1',26,teal,True)


def trials(b,k,t):
    """Two waits for successes, each ending on its final trial."""
    L,T,R,D=b.line,b.text,b.rect,b.dot
    if k<=7:
        T(309,116,'Wait X',28,blue,True)
        T(625,116,'Wait Y',28,teal,True)
        T(309,158,'Success   ½',24,ink)
        T(625,158,'Success   ¾',24,ink)
        for i in range(2):
            y=231+i*92
            if k==7 and i:continue
            T(114,y,f'({i+1}, {4-i})',27,ink,True)
            # Right-align the X sequences at their common success. One
            # failure has moved from Y into X in the second row.
            for wait,n in enumerate((i+1,4-i)):
                for j in range(n):
                    x=(477+94*j if wait else 359-94*(n-1-j))
                    success=j==n-1
                    target=k==6 and ((wait and i==0 and j==0 and t>0) or
                                     (not wait and i==1 and j==0 and t>.5))
                    edge=gold if target else (teal if wait else blue)
                    R(x-39,y-31,78,62,peach if target else mint if wait else pale,edge)
                    T(x,y,'S' if success else 'F',28,edge,True)
        T(485,409,'S = success       F = failure',24,ink,True)
        return
    T(482,111,'Weights as multiples of 3/512',27,ink,True)
    T(128,175,'Success',23,ink,True)
    swapped=k==9 and t>0
    T(128,229,'X    ¾' if swapped else 'X    ½',26,blue,True)
    T(128,284,'Y    ½' if swapped else 'Y    ¾',26,teal,True)
    T(128,414,'(X, Y)',24,ink,True)
    L([(248,385),(862,385)])
    for j in range(4):
        x=315+160*j
        T(x,416,f'({j+1}, {4-j})',23,ink,True)
        if k==8 and j>3*t:continue
        # Keep the old profile in outline while the swapped bars appear
        # one at a time. No intermediate height represents a probability.
        if swapped:
            R(x-53,384-23*2**j,106,23*2**j,light,grey)
            if j+1>4*t:continue
        scale=2**(3-j if swapped else j)
        h=23*scale
        R(x-45,384-h,90,h,teal if swapped else blue)
        T(x,359-h,f'{scale}×',24,ink,True)


def draw(b,art,t):
    kind,k=art.split();k=int(k)
    T,L,R,D=b.text,b.line,b.rect,b.dot
    def axes(x,y,n=270):
        L([(x,y-n-12),(x,y),(x+n+16,y)])
        T(x-26,y-n,'1',21);T(x+n,y+23,'1',21);T(x-18,y+21,'0',21)
        T(x-40,y-n/2,'y',24,ink,True);T(x+n/2,y+22,'x',24,ink,True)
    if kind=='lattice' and k>=5:return trials(b,k,t)
    if kind=='square':return sum_picture(b,k,t)
    if kind in ('triangle','slice'):
        x,y,n=244,402,270
        pos=lambda u,v:(x+u*n,y-v*n)
        R(x,y-n,n,n,light,grey)
        if (kind=='triangle' and k>0) or kind=='slice':
            b.d.polygon([pos(0,0),pos(0,1),pos(1,1)],pale)
            L([pos(0,0),pos(1,1)],blue,3)
        axes(x,y)
        def leg(s1,s2='',s3=''):
            for i,s in enumerate((s1,s2,s3)):
                T(704,197+i*64,s,25,[ink,teal,gold][i],i==0,316)
        if kind=='triangle':
            if k==0:leg('Earlier → x','Later → y')
            if k==1:
                leg('Exchange labels','Original point','Reordered point')
                D(*pos(.83,.28),10,teal)
                D(*pos(.83-.55*t,.28+.55*t),10,gold)
            if k==2:
                leg('Sorted times','Two orders','One location')
            if k==3:
                leg('Late first time','Possible second times')
                v=.25+.54*t
                L([pos(v,v),pos(v,1)],teal,10)
            if k==4:
                leg('Cumulative mass','Overlap only')
                v=.53*t
                b.d.polygon([pos(0,0),pos(0,.78),pos(v,.78),pos(v,v)],mint,teal)
                L([pos(0,.78),pos(v,.78),pos(v,0)],gold,3)
        if kind=='slice':
            lev=.25+.55*t if k<2 else .72
            leg('Fix y','Horizontal slice','Normalize' if k>=2 else '')
            L([pos(0,lev),pos(lev,lev)],teal,16 if k<2 else 5)
            D(*pos(lev,lev),7,teal)
            if k==4:L([pos(.35,.35),pos(.35,1)],gold,4)
    elif kind=='lattice':
        if k==0:T(704,246,'X + Y = 5',29,ink,True)
        for i in range(1,6):
            T(170+i*57,418,i,22);T(174,437-57*i,i,22)
            for j in range(1,6):
                hit=i+j==5 and k>0 and (k>1 or i<=4.9*t)
                D(170+i*57,437-57*j,14 if hit else 8,teal if hit else light)
        T(335,119,'Wait Y ↑',24);T(493,419,'X',22,ink,True)
        if k==1:
            T(709,198,'Positive waits',25,ink,True)
            T(709,260,'X + Y = 5',27,teal,True)
            T(709,321,'Possible splits',25,ink,True)
        if k>1:
            for i in range(4):
                blend=0 if k<3 else t if k==3 else 1
                h=(74-46*blend)*(1+.68*blend)**i
                R(578+i*72,351-h,54,h,blue)
                T(605+i*72,381,f'{i+1}, {4-i}',22)
            T(715,129,'Weights by split',24,blue,True)
            T(715,174,'Same p' if blend==0 else 'Different probabilities',21,ink)
    elif kind=='par':
        T(211,129,'Input (x, y)',26,ink,True)
        T(694,109,'Output (u, v)',26,ink,True)
        R(141,211,140,140,pale,blue)
        T(418,277,'←' if k==2 else '→',52,ink,True)
        # Each input corner and its image share a number. Revealing the
        # exact edges avoids passing through an unrelated singular map.
        coords=[(0,0),(1,0),(1,1),(0,1)]
        inp=[(141+140*x,351-140*y) for x,y in coords]
        out=[(554+140*(x+y),286-140*(x-y)) for x,y in coords]
        for i,(x,y) in enumerate(inp):
            D(x,y,8,gold if i%2 else teal)
            T(x,y+(-31 if i>=2 else 31),str(coords[i]).replace(' ',''),23,ink)
        if not k:
            T(692,274,'Area?',34,ink,True)
            return
        shown=4 if k!=1 else min(4,1+int(4*t))
        if shown==4:b.d.polygon(out,mint,teal,width=4)
        elif shown>1:L(out[:shown],teal,4)
        for i,(x,y) in enumerate(out[:shown]):
            D(x,y,8,gold if i%2 else teal)
            u,v=coords[i]
            # Keep labels clear of the header, the polygon and the equation.
            xx=x+(-48 if i==0 else 48 if i==2 else 71)
            T(xx,y,f'({u+v},{u-v})'.replace('-','−'),23,ink)
        if k==3:
            T(213,434,'Area   1',25,blue,True)
            T(694,286,'Area   2',26,teal,True)
    elif kind=='dots':
        if k==4:
            for i in range(4):
                for j in range(4):
                    x,y=327+i*81,180+j*64
                    if j==0:T(x,126,f'Y{i+1}',22)
                    if i==0:T(257,y,f'X{j+1}',22)
                    R(x-34,y-25,68,50,pale if i!=j else mint)
                    if i+j<=6*t:T(x,y,'Cov',22,teal if i==j else ink)
        else:
            L([(130,382),(830,382)]);L([(480,124),(480,409)])
            T(857,382,'X',24,ink,True)
            T(480,103,'Y = X²' if k!=3 else 'Y',22,ink,True)
            if k>0:L([(130,289),(830,289)],gold,3)
            for i in range(11):
                for sign in [-1,1]:
                    if k==3:
                        for j in range(1,7):
                            if i<9-j/2:D(480+37*i*sign,289+34*(j-3),7,blue if sign<0 else teal)
                    elif i<=10*t or k:
                        D(480+30*sign*i,382-2.5*i*i,10,blue if sign<0 else teal)
            if k==2:L([(300,292),(660,292)],teal,5)
    elif kind=='scatter':
        if k<=2:
            L([(144,400),(827,400)]);L([(144,400),(144,144)])
            for i in range(29):
                D(192+(12+8*(t if k==0 else 1))*i,363-6*i+math.sin(i*4)*33,9,teal)
            T(473,130,'Changing units' if k==0 else 'Positive association',26,ink,True)
        else:
            for i,v in enumerate(['−1, −1','−1, +1','+1, −1','+1, +1']):
                T(260,196+i*62,v,26)
                if t>.18*i:T(655,196+i*62,['−2, 0','0, −2','0, +2','2, 0'][i],27,teal if i!=3 else gold,True)
            T(260,129,'Input signs',25,ink,True);T(655,129,'Sum, difference',25,ink,True)
