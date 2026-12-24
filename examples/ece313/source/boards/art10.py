"""Figures for Unit 10. Drawing coordinates in 960 by 720 teaching board units."""
from board import *

def bell(b,cx,base,spread,height,color):
    pts=[(x,base-height*math.exp(-.5*((x-cx)/spread)**2)) for x in range(100,861,2)]
    b.line(pts,color,5)


def scale_check(b,k,t):
    L,T,D,R=b.line,b.text,b.dot,b.rect
    if k<=6:
        for j,(x,v) in enumerate([(318,3),(653,7)]):
            T(x,135,'Scale A',24,ink,True)
            R(x-96,174,192,62,pale,blue)
            T(x,205,f'{v} g',28,blue,True)
            if k==5:
                L([(x,241),(x,291)],grey)
                R(x-96,296,192,62,mint,teal)
                T(x,327,f'{v*v} g²',28,teal,True)
        T(482,407,'Both readings are equally likely',23,ink,True)
        if k==6:T(482,310,'V estimates the variance of T',27,teal,True)
        if k==4:T(482,310,'True weight   5 g',27,ink,True)
        return
    copied=k==8
    T(403,118,'Second reading',25,ink,True)
    T(125,261,'First',24,ink,True)
    T(125,298,'reading',24,ink,True)
    for i,v in enumerate((3,7)):
        y=243+113*i
        T(224,y,v,25,ink,True)
        T(333+131*i,172,v,25,ink,True)
        for j,w in enumerate((3,7)):
            x=333+131*j
            allowed=not copied or i==j
            R(x-59,y-48,118,96,mint if allowed else light)
            T(x,y,v*w if allowed else '×',29,teal if allowed else grey,True)
    T(729,195,'Products',27,ink,True)
    T(729,257,'Copy' if copied else 'Independent',25,teal,True)
    T(729,322,'½ per pair' if copied else '¼ per pair',24,ink,True)


def average_picture(b,k,t):
    L,T,D,R=b.line,b.text,b.dot,b.rect
    if k==4 or k==11:
        T(426,116,'Equal',24,ink,True)
        T(709,116,'Adjusted',24,ink,True)
        for j,d in enumerate([.10,-.16,.06]):
            y=192+88*j
            T(140,y,'Sensor '+str(j+1),25,ink,True)
            for x,w in [(426,1/3),(709,1/3+d)]:
                R(x-120,y-25,round(480*w),50,pale if x==426 else mint)
                T(x,y,'⅓' if x==426 else '⅓ '+('+' if d>0 else '−')+' '+format(abs(d),'.2f'),24,
                  blue if x==426 else teal,True)
        T(517,430,'Error variance of each sensor   1',24,ink)
        return
    if k in (9,10):
        X=lambda v:140+(v-10)*68
        L([(112,304),(834,304)],ink)
        for v in range(10,21,2):
            L([(X(v),298),(X(v),314)],ink)
            T(X(v),337,v,24)
        for v,label,color in [(12,'Mean',blue),(18,'Reading',teal)]:
            L([(X(v),182),(X(v),302)],color,3)
            T(X(v),155,label,26,color,True)
            D(X(v),304,10,color)
        if k==10:
            L([(X(12),249),(X(16),249)],gold,6)
            D(X(16),249,9,gold)
            L([(X(16),249),(X(16),302)],gold)
            T(X(16),210,'Estimate',25,gold,True)
        T(480,412,'Temperature (°C)',25,ink,True)
        return
    T(320,122,'Signal',25,blue,True)
    T(605,122,'Noise',25,gold,True)
    T(822,122,'Reading',25,ink,True)
    for i in range(1 if k<7 else 3):
        y=201+94*i
        if k>=7:T(103,y,['First','Second','Mean'][i],24,ink,True)
        for x,txt,col,bg in [(320,'Y',blue,pale),(605,'N' if k<7 else ['N₁','N₂','(N₁ + N₂) / 2'][i],gold,peach),
                             (822,'X' if k<7 else ['X₁','X₂','(X₁ + X₂) / 2'][i],ink,light)]:
            R(x-89,y-28,178,56,bg)
            T(x,y,txt,23,col,True,166)
        T(463,y,'+',27,ink,True)
        T(715,y,'=',27,ink,True)
    if k<7:
        T(471,317,'Mean noise   0',25,ink)
        T(471,382,'Signal and noise are uncorrelated',25,teal,True)


def draw(b,art,t):
    case,num=art.split()
    k=int(num)
    T,L,D,R=b.text,b.line,b.dot,b.rect
    if case=='risk' and k>=4:return scale_check(b,k,t)
    if case=='mix' and k>=4:return average_picture(b,k,t)
    if case in ('center','repeat') and (case=='center' or k<2):
        X=lambda n: 130+112*(n-7)
        L([(71,352),(790,352)])
        for n in range(7,13):
            L([(X(n),349),(X(n),363)])
            T(X(n),393,n,27,ink)
        T(834,392,'grams',24,grey)
        vals=[7,11,12]
        if case=='repeat':
            T(480,131,'One parcel, three readings',27,ink,True)
            for i,n in enumerate(vals):
                if k or t>i*.31:
                    D(X(n),310,19,blue)
                    T(X(n),247,'#'+str(i+1),23,blue)
            if k:
                D(X(10),310,t*19,teal)
                if t>.3:T(X(10),247,'Mean',24,teal,True,101)
            return
        if k==0:
            T(480,125,'Known mean or fitted center?',26,ink,True)
            for n,c,label in [(9,gold,'9 g'),(10,teal,'10 g')]:
                T(X(n),198,label,23,c,True)
                L([(X(n),226),(X(n),350)],c,4)
            for i,n in enumerate(vals):
                D(X(n),283,13,blue)
            return
        m=9+min(1,max(0,(t-.4)*5)) if k==1 else 10
        L([(X(m),152),(X(m),350)],teal,4)
        for i,n in enumerate(vals):
            y=188+60*i
            D(X(n),y,10,blue)
            L([(X(n),y),(X(m),y)],blue,4)
            sq=(n-m)**2
            if k!=1 or .2<t<=.4 or t>.8:
                R(726,y-16,16*sq,32,pale)
                T(744+16*sq,y,int(sq),22,blue,True)
            elif k==1 and (0<t<=.2 or .6<t<=.8):
                T(750,y,f'{round(n-m):+d}'.replace('-','−'),24,blue,True)
        T(268,121,'Center at '+format(m,'.3g')+' g',24,teal,True)
        T(738,121,'Deviations' if k==1 and (t<=.2 or .4<t<=.8) else 'Squared distances',22,blue,True)
        if k==1 and (.35<=t<=.4 or t==1):
            T(478,426,'Total   '+('14' if t==1 else '17')+' g²',24,teal,True)
        if k>=2:T(480,431,'Fit saves 17 − 14 = 3 g²' if k==2 else 'One constraint • deviations sum to zero',23,teal,True)
    elif case=='repeat':
        L([(98,368),(860,368)])
        T(480,416,'Population mean',24,ink)
        L([(480,139),(480,377)],grey,2)
        bell(b,480,368,148,91,blue)
        T(220,177,'Single reading',22,blue,True)
        if k==2:
            for j,z in enumerate([17,62,-25,-90,-44,36,-6,77,-106,35,13]):
                if t>=j/12:D(480+z,347-20*(j%2),8,teal)
            T(723,218,'Sample means',22,teal,True)
        else:
            a=1+t if k==3 else 2
            bell(b,480,368,148/a,91*a,teal)
            T(700,177,'Mean of four',22,teal,True)
            if k==4:
                L([(480,311),(554,311)],gold,5)
                for x in (480,554):L([(x,301),(x,321)],gold,3)
                T(735,274,'1 std. error',22,gold)
    elif case=='risk':
        X=lambda x: 480+118*(x-5)
        L([(480,132),(480,333)],grey,2)
        T(480,112,'True weight',23,ink)
        for i,vals in enumerate([(3,7),(5,6)]):
            y=199+133*i
            L([(151,y),(806,y)],grey,2)
            T(96,y,'A' if i==0 else 'B',27,ink,True)
            for j,v in enumerate(vals):
                if k or t>=.16*(i*2+j):
                    D(X(v),y,12,blue)
                    T(X(v),y+35,f'{v} g',23,blue)
                    if k==1 and t>(.0 if i==0 else .5):L([(480,y-20-j*5),(X(v),y-20-j*5)],gold,4)
            if k==1 and t>(.25 if i==0 else .75):T(844,y,'4' if i==0 else '0.5',26,gold,True)
            if k>=2:
                avg=sum(vals)/2
                D(X(avg),y-26,10,teal)
                if i==1:
                    L([(480,y-26),(X(avg),y-26)],teal,4)
                    T(620,y-29,'Bias',23,teal,True)
                if k>=3:L([(X(vals[0]),y+9),(X(vals[1]),y+9)],blue,3)
        if k==1:T(839,123,'MSE (g²)',22,gold,True)
        if k>=2:T(480,425,'Green marks the mean reading',23,teal)
    elif case=='delay':
        X=lambda x: 145+x*66
        Y=lambda y: 397-y*43
        b.d.polygon([(X(0),Y(0)),(X(0),Y(6)),(X(6),Y(6))],fill=pale,outline=blue,width=3)
        for j in [0,2,4,6]:
            T(X(j),424,j,22)
            if j:T(116,Y(j),j,22)
        T(283,111,'Later time Y',23,blue,True)
        T(725,406,'Earlier time X',23,blue,True)
        if k<5:
            u=2 if k<=2 else 2+3*t if k==3 else 5-4*t
            if k==0 or k==1 and 8.7*t<6.7: L([(X(u),Y(0)),(X(u),Y(6))],grey,3)
            else:
                end=Y(u)+min(1,(87*t-67)/20)*(Y(6)-Y(u)) if k==1 else Y(6)
                L([(X(u),Y(u)),(X(u),end)],gold,8)
                T(732,184,f'{u:.2g} to 6 minutes',25,gold,True)
            if k>=2:
                L([(X(0),Y(3)),(X(6),Y(6))],teal,3) if k>=3 else None
                D(X(u),Y((u+6)/2),12,teal)
                T(732,254,'Midpoint',24,teal,True)
                if k==4:T(732,310,'Spread varies',24,gold)
        else:
            L([(X(0),Y(4)),(X(6),Y(4))],teal,5)
            T(725,223,'One constant',26,teal,True)
    elif case=='line':
        X=lambda u:480+130*u
        Y=lambda v:264-95*v
        L([(154,264),(800,264)],grey,2)
        L([(480,111),(480,410)],grey,2)
        T(834,264,'X',25)
        T(452,119,'Y',25)
        if k<=1:
            points=[(X(x),Y(.72*x*x-1.35)) for x in np.linspace(-2,2,99)]
            L(points,blue,5)
            slope=(.45*math.sin(2.5*math.pi*t) if k==0 else .45*(1-t))
            L([(X(-2),Y(-.39-2*slope)),(X(2),Y(-.39+2*slope))],gold,5)
            # Move the origin to the vertex of the parabola.
            L([(154,264),(800,264)],'white',3)
            L([(154,Y(-1.35)),(800,Y(-1.35))],grey,2)
            L([(480,111),(480,410)],grey,2)
            L(points,blue,5)
            L([(X(-2),Y(-.39-2*slope)),(X(2),Y(-.39+2*slope))],gold,5)
            R(811,242,50,42,'white')
            T(828,Y(-1.35),'X',25)
        else:
            for j,x in enumerate(np.linspace(-2,2,11)):
                d=.26+.12*math.sin(1.2*j)
                for y in (x*.52-d,x*.52+d):
                    D(X(x),Y(y),7,blue)
                    if k>=3:L([(X(x),Y(y)),(X(x),Y(x*.52))],teal,2)
            slope=.52 if k>2 else t*.52
            L([(X(-2.3),Y(-2.3*slope)),(X(2.3),Y(2.3*slope))],gold,4)
            D(480,264,9,gold)
            T(294,149,'Through the means' if k==2 else 'Residuals',22,gold if k==2 else teal,True)
    elif case=='mix':
        if k in (0,1):
            for i,(c,label) in enumerate([(blue,'Sensor 1'),(gold,'Sensor 2')]):
                y=181+143*i
                T(154,y,label,25,c,True)
                L([(276,y),(871,y)],grey,2)
                for j in range(9):
                    x=570+(j-4)*36*(1 if not i else math.sqrt(3))
                    if j/10<=t or k>0:D(x,y,9,c)
                if k==1:T(445,y+40,'Weight w' if i==0 else 'Weight 1 − w',23,c)
            L([(570,123),(570,353)],grey,2)
            T(570,409,'Same target',23,grey)
        else:
            X=lambda w:201+551*w
            Y=lambda r:399-84*r
            L([(201,125),(201,399),(792,399)])
            for j in range(1,4):T(173,Y(j),j,22)
            for w in (0,.5,1):T(X(w),426,str(w),22)
            T(111,145,'MSE',25)
            T(827,400,'w',25)
            points=[(X(w),Y(w*w+3*(1-w)**2)) for w in np.linspace(0,1,121)]
            L(points[:max(2,round(121*t))] if k==2 else points,blue,5)
            if k==3:
                D(X(.75),Y(.75),10,gold)
                T(X(.75),286,'Minimum',24,gold,True)
    else:raise ValueError(art)
