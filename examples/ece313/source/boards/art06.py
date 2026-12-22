from board import *
def graph(b,xmin,xmax,ymax,ticks,curves,shades=(),label=''):
    def X(v):return 123+710*(v-xmin)/(xmax-xmin)
    Y=lambda h:390-223*h/ymax
    def pts(l,r,fn):return [(X(v),Y(fn(v))) for v in np.linspace(l,r,170)]
    for l,r,fn,c in shades:
        if l<r:b.d.polygon([(X(l),390)]+pts(l,r,fn)+[(X(r),390)],c)
    b.line([(103,390),(866,390)])
    b.line([(X(0) if xmin<=0<=xmax else 123,390),(X(0) if xmin<=0<=xmax else 123,147)],grey,2)
    for x in ticks:
        v,text=x if isinstance(x,tuple) else (x,str(x))
        b.line([(X(v),390),(X(v),399)])
        b.text(X(v),422,text,23)
    for l,r,fn,c in curves:
        b.line(pts(l,r,fn),c,5)
    b.text(480,121,label,25,ink,True)
    return X,Y
def draw(b,art,t):
    kind,k=art.split();k=int(k);T,R,L,D=b.text,b.rect,b.line,b.dot
    if kind=='pulse':
        f=lambda x: 2
        u=.5 if k!=1 else 1-t/2
        h=lambda x:1/u
        s=.12 if k<3 else .12+.12*t
        a=.36 if k<3 else .36-.12*t
        if k==4:
            a=t; s=0
        lab=['Uniform timing error','Area = 1','Mass between a and b','Give the point zero width','Cumulative probability'][k]
        if k!=4:
            X,Y=graph(b,0,1,2,[0,(.5,'½ s'),(1,'1 s')],[],[],lab)
        if k==0:L([(X(0),380),(X(.5),380)],blue,8);T(300,270,'Height?',34,blue)
        elif k==4:
            fn=lambda x:min(2*x,1)
            X,Y=graph(b,0,1,1,[0,(.5,'½ s'),(1,'1 s')],[(0,t,fn,blue)],[],lab)
            D(X(t),Y(fn(t)),9,gold)
            T(80,167,'1',23)
        else:
            R(X(0)+1,Y(h(0)),X(u)-X(0),390-Y(h(0)),pale,blue)
            if k in (2,3):
                R(X(s),Y(2),X(a)-X(s),223,mint,teal)
                if k==2:T(X(s),360,'a',25);T(X(a),360,'b',25)
            T(78,Y(h(0)),f'{h(0):.2g}',24,blue)
    elif kind=='uni':
        left=2 if k==0 else 2+4*t if k==1 else 2
        h=1/(10-left)
        X,Y=graph(b,0,11,.25,[0,2,4,6,8,10],[],[],['Arrival time in minutes','Remaining arrival times','Width and midpoint'][k])
        R(X(left),Y(h),X(10)-X(left),390-Y(h),pale,blue)
        if k<2:
            R(X(8),Y(h),X(10)-X(8),390-Y(h),mint,teal)
            L([(X(6),180),(X(6),390)],gold,4)
            T(X(6)-39,201,'Now',24,gold,True)
        else:
            L([(X(6),222),(X(6),390)],gold,3);T(X(6),195,'Midpoint',26,gold)
        T(75,Y(h),f'{h:.3g}',21)
    elif kind=='cut':
        x=185+570*t
        for y in [220,330]:
            edge=x if y==220 else 1140-x+(-180)
            L([(480,155),(480,380)],grey,2)
            L([(100,y),(edge,y)],teal if edge>=480 else blue,13)
            L([(edge,y),(860,y)],gold if edge<480 else blue,13)
            D(edge,y,15,ink)
        T(480,125,'Midpoint',25)
    elif kind=='exp':
        if k==0:
            T(480,157,'First arrival',29)
            L([(120,300),(840,300)],grey,4);R(120,248,390*t,50,pale)
            for x in [650,732,795]:D(x,300,10,teal)
            T(120,340,0);T(510,340,'t')
        else:
            f=lambda x:math.exp(-x)
            X,Y=graph(b,0,4,1,[0,1,2,3,4],[(0,4*t if k==1 else 4,f,blue)],[],['','Survival at unit rate','Compare two surviving groups','Find the halfway point','Negative slope of survival at unit rate'][k])
            T(80,Y(1),'1')
            if k==4:
                a=.36+1.22*t
                L([(X(v),Y(f(a)*(1+a-v))) for v in [a-.32,a+1]],gold,4)
                D(X(a),Y(f(a)),9,gold)
                T(639,215,'Density = −slope',26,gold,True)
            if k==2:
                for a,c in [(1,teal),(1+1.4*t,gold)]:
                    L([(X(a),390),(X(a),Y(f(a))),(X(0),Y(f(a)))],c,3)
                    D(X(a),Y(f(a)),9,c)
            if k==3:
                x=math.log(2)
                L([(X(0),Y(.5)),(X(x),Y(.5)),(X(x),390)],teal,4)
                T(80,Y(.5),'½',25,teal)
    elif kind=='ticks':
        T(480,154,'Inspect at integer seconds',28)
        for i in range(5):
            x=145+165*i;L([(x,246),(x,324)]);T(x,352,i)
            if i<4:R(x+3,250,159,70,mint if i==2 and t>.45 else pale)
        if t>.4:D(561,285,13,gold);T(561,214,'Arrival',26,gold)
    elif kind=='time':
        T(480,142,['Detector fires at hit two','Still silent at three seconds','Count through time t','Given six arrivals'][k],28)
        if k<2:
            for n in range(3):
                y=222+85*n;L([(151,y),(746,y)],grey,3)
                for x in [330,625][:n]:D(x,y,12,blue)
                T(794,y,str(n),25)
                if k==1 and t>.25*n:T(853,y,'✓' if n<2 else '×',31,teal if n<2 else gold,True)
        else:
            R(120,246,720*(1/3 if k==3 else .73)*t,74,mint)
            L([(120,283),(840,283)])
            for x in [192,251,431,477,738,799]:D(x,283,12,blue)
            T(120,352,'0');T(840,352,'End')
            T(360 if k==3 else 645,211,'First third' if k==3 else 't',23,teal)
    elif kind=='gamma':
        f=lambda x:x*math.exp(-x)
        g=lambda x:x*x*math.exp(-x)/2
        X,Y=graph(b,0,7,.4,range(8),[(0,7,f,blue)]+([(0,7*t,g,teal)] if k else []),[], 'Waiting time at unit rate')
        T(222,158,'2 hits',23,blue,True)
        if k:T(426,214,'3 hits',23,teal,True)
    elif kind=='stretch':
        a=[1,1+t,-2,2][k];offset=1 if k==2 else t if k==3 else 0
        g=lambda x:2*((x-offset)/a)/abs(a)
        l,r=sorted([offset,offset+a])
        X,Y=graph(b,-1,3,2,[-1,0,1,2,3],[(l,r,g,teal)],[(l,r,g,mint)],['Original density','Double the width','Flip the axis','Shift the center'][k])
        T(73,Y(max(g(l),g(r))),f'{max(g(l),g(r)):.2g}',22,teal)
    elif kind=='bell':
        if k==5:
            T(480,127,'Squared reading greater than 14²',27,ink,True)
            for j in range(2):
                if j and t<.56:break
                y=203+166*j
                T(79,y,'Z' if j else 'X',28,ink,True)
                L([(126,y),(882,y)],ink,3)
                for start,stop in [(126,210),(798,882)]:
                    L([(start,y),(stop,y)],gold,8)
                for v in [-14,10,14]:
                    x=504+21*v
                    D(x,y,10,blue if v==10 else gold)
                    if v!=10:D(x,y,6,'white')
                    T(x,y+37,str((v-10)//2 if j else v).replace('-','−'),25,blue if v==10 else gold,True)
            if t>.23:T(486,288,'Subtract 10 and divide by 2',26,ink,True)
            return
        f=lambda x:math.exp(-x*x/2)
        shade=[[],[],[(2,2+2*t,f,gold)],[(-1,-1+3*t,f,mint)],[(-4,-1.5,f,peach),(1.5,4,f,peach)]][k]
        ticks=[(i,str(i*2+10)) for i in [-3,-2,-1,0,1,2,3]] if not k else range(-3,4)
        X,Y=graph(b,-4,4,1,ticks,[(-4,4,f,blue)],shade,['Sensor reading','Standard deviations','Right tail','Between two cutoffs','Symmetric cutoffs'][k])
        if k<=2:L([(X(2),186),(X(2),390)],gold,4)
