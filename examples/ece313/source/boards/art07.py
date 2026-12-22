from art06 import *
def draw(b,art,t):
    kind,k=art.split();k=int(k)
    T,L,R,D=b.text,b.line,b.rect,b.dot
    if kind=='over':
        R(150,130,440,52,pale,blue);T(370,157,'Camera 1',26,ink,True)
        R(370,185,440,52,mint,teal);T(590,212,'Camera 2',26,teal,True)
        for i in range(4):
            L([(150+i*220,246),(150+i*220,409)],grey,2);T(150+i*220,429,i,22)
        for i in range(3):T(260+i*220,277,'ABC'[i],26)
        if k==0:
            T(480,352,'?',42,ink,True)
        elif k==2:
            for i in range(3):T(260+i*220,357,'1 − B' if i!=1 else 'B',30,teal,True)
        else:
            L([(151,325),(808,325)],grey,1); L([(151,383),(808,383)],grey,1)
            if t>.12:D(473,325,12,gold)
            if t>.5:D(260,383,12,blue);D(720,383,12,blue)
            if k>=3:
                T(85,325,'Shared',21,gold);T(85,383,'Distinct',21,blue)
    elif kind=='hist':
        scale=.8+.8*t if k==1 else 1
        if k==0:
            X,Y=graph(b,-3,3,1,[-2,-1,0,1,2],[],[],'One uniform error')
            R(X(-1),Y(.5),X(1)-X(-1),390-Y(.5),pale,blue)
        else:
            f=lambda x: math.exp(-.5*(x/scale)**2)/scale
            graph(b,-5,5,1.3,[-4,-2,0,2,4], [(-5,5,f,teal)], [(-scale,scale,f,mint)],'Spread of a sum' if k==1 else 'Standardized sum in the limit')
    elif kind=='cells':
        f=lambda x: math.exp(-.5*((x-4)/1.4)**2)
        X,Y=graph(b,-.5,8.5,1.12,range(9),[],[],'Count' if k!=2 else 'Continuous time')
        if k!=2:
            for i in range(9):
                R(X(i-.5),Y(f(i)),78,390-Y(f(i)),mint if k and i<=4 and i<5*t else pale,'white')
            if k==1:L([(X(4.5),157),(X(4.5),393)],gold,4);T(X(4.5)+36,174,4.5,24,gold)
        b.line([(X(x),Y(f(x))) for x in np.linspace(-.5,8.5,190)],blue,4)
    elif kind=='fit':
        if k==5:
            f=lambda v: math.exp(-2/v)/math.sqrt(2*math.pi*v) if v>0 else 0
            X,Y=graph(b,0,12,.14,[0,2,4,6,8,10,12],[(0,12,f,blue)],[],
                      'Density at the reading as variance changes')
            T(744,346,"Variance",24,ink,True)
            L([(X(4),Y(f(4))),(X(4),389)],teal,3)
            D(X(4),Y(f(4)),10,teal)
            T(X(2.3),316,"Rising",24,teal,True)
            T(X(7),316,"Falling",24,gold,True)
            return
        mu=1+t*2 if k==1 else 1
        s=1 if k<=1 else (1+2*t if k==2 else 3) if k<5 else 2-t*1.5
        reading=1 if k==6 else 3
        f=lambda x: math.exp(-.5*((x-mu)/s)**2)/(math.sqrt(2*math.pi)*s)
        X,Y=graph(b,-3,7,.9 if k==6 else .44,[-3,-1,1,3,5,7],[(-3,7,f,blue)],[],
                  f'Center {mu:.1f}     Standard deviation {s:.1f}')
        L([(X(reading),171),(X(reading),390)],gold,3)
        D(X(reading),Y(f(reading)),11,gold)
        T(X(reading)+85,165,'Reading',24,gold,True)
    elif kind=='map':
        if k<3:
            v=math.sqrt(1+1.25*t) if k==2 else 1
            trace=1 if k==2 else min(t/.72,1) if k==1 else 0
            fill=1 if k==2 else max(0,(t-.72)/.28) if k==1 else 0
            u=226+571*v/2
            z=226+571*v*v/4
            for y,text,r in [(190,'Input X',2),(350,'Output Y',4)]:
                T(118,y,text,25,ink,True)
                if r==4:R(226,y-16,z-226,32,mint)
                elif fill:R(226,y-16,(u-226)*fill,32,pale)
                L([(226,y),(797,y)],ink,3)
                for i in range(r+1):
                    x=226+571*i/r;D(x,y,5,ink);T(x,y+(39 if r==4 else -39),i,24)
            for i in range(9):
                x=i*.25
                col=teal if fill and x<=v*fill else grey
                L([(226+571*x/2,190),(226+571*x*x/4,350)],col,3)
            D(z,350,8,gold)
            if trace:
                L([(z,350),(z+(u-z)*trace,350-160*trace)],gold,5)
                D(z+(u-z)*trace,350-160*trace,8,gold)
            if k==2 and t>.85:
                T(u,143,'√y',28,gold,True)
                T(z,427,'y',28,gold,True)
        elif k==3:
            # The curve exits at the top. A flat cap at the origin would
            # falsely suggest the density has a finite maximum.
            X,Y=graph(b,0,4,1,range(5),[],[],'Density of squared input')
            xs=np.geomspace(.055,4,200)
            curve=[(X(v),Y(1/(4*math.sqrt(v)))) for v in xs]
            b.d.polygon([(X(0),390),(X(0),curve[0][1])]+curve+[(X(4),390)],pale)
            L(curve,blue,5)
            L([(X(.16),169),curve[0],(X(.033),177)],blue,4)
            for x,label in [(1,'¼'),(2.25,'⅙')]:
                h=1/(4*math.sqrt(x))
                D(X(x),Y(h),7,teal)
                T(X(x),Y(h)-31,label,26,teal,True)
        else:
            a=lambda x:1
            X,Y=graph(b,0,1,1.1,[0,.3,1],[(0,1,a,teal)],[(0,.3*(t if k==4 else 1),a,mint)],'Density of the score')
            T(86,Y(1),'1',25)
    elif kind=='quant':
        if k<3:
            L([(112,185),(848,185)]);T(480,128,'Input voltage',26)
            for i in range(11):
                if i==5:continue
                x=130+70*i; dest=310 if i<5 else 650
                D(x,185,7,blue if i<5 else teal)
                if k>0:
                    L([(x,185),(x+(dest-x)*t,185+150*t)],blue if i<5 else teal,2)
            for x,v in [(310,'−a'),(650,'a')]:
                D(x,335,16,blue if x<480 else teal); T(x,388,v,30)
            T(480,185,'0',25)
        else:
            f=lambda x:(x-1)**2+1/3
            X,Y=graph(b,0,2,1.4,[0,1,2],[(0,2,f,blue)],[],'Mean squared error for a uniform input on [−2, 2]')
            x=t if k==4 else .28;D(X(x),Y(f(x)),11,gold)
    elif kind=='fold':
        if k<2:
            for y,label in [(200,'Input'),(355,'Output')]:
                T(111,y,label,25,ink,True)
                L([(193 if y==200 else 353,y),(833,y)])
                for i in range(-1 if y==200 else 0,4):
                    D(353+160*i,y,6);T(353+i*160,y+37,i,24)
            yy=t*2 if k else 3
            for i in range(-4,13):
                a=i/4
                if abs(a)<=yy:L([(353+160*a,212),(353+160*abs(a),344)],gold if a<0 else blue,3)
        else:
            h=lambda x:.5 if x<1 else .25
            X,Y=graph(b,0,3,.58,[0,1,2,3],[(0,3,h,blue)],[(0,3*t if k==2 else 3,h,pale)],'Folded density')
            T(76,Y(.5),'½',25);T(76,Y(.25),'¼',25)
