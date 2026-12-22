"""Receiver likelihoods and a cumulative delay distribution."""
from board import *

def draw(b,art,t):
    tag,stage=art.split()
    k=int(stage)
    T,L,D,R=b.text,b.line,b.dot,b.rect
    if tag=='source':
        if k==0:
            T(480,131,'Fraction flagged within each source',25,ink,True)
            for i in range(2):
                y=225+i*127
                T(204,y,['Old','New'][i],28,ink,True)
                for j in range(4):
                    active=j<(1+2*i)*t
                    R(300+j*120,y-44,102,88,mint if active else light)
                    if active:T(351+j*120,y,'Flag',24,teal,True)
            return
        for i in range(2):
            y=163+164*i
            n=[80,20][i]
            h=[20,15][i]
            T(133,y+15,['Old','New'][i],26,ink,True)
            for j in range(n):
                active=k>=2 and (j<h*t or (k==3 and j<h))
                x=238+32*(j%20)
                yy=y-25+32*(j//20)
                if k!=1 or j<=t*n:R(x-13,yy-13,27,27,teal if active else light)
            if k==1:T(130,y+58,str(n),25,blue)
            if k>=2 and t>.6:T(135,y+59,str(h)+' flags',24,teal,True)
        if k==3:T(480,421,'Old  ·  20 flagged              New  ·  15 flagged',26,teal,True)
    elif tag=='tries':
        if k<3:
            for i in range(2):
                y=202+i*147
                T(141,y,['Old','New'][i],25,ink,True)
                if k==0:
                    n=[1,4][i]
                    for j in range(8):
                        active=j<n*t
                        R(252+78*j,y-34,69,68,mint if active else light)
                        T(286+78*j,y,'✓' if active else '×',30,teal if active else grey,True)
                elif k==1:
                    for j in range(4):
                        if j>t*4:continue
                        R(241+160*j,y-40,145,80,mint if j==3 else light)
                        frac=[['7/8','1/8'],['1/2','1/2']][i][int(j==3)]
                        T(312+160*j,y-14,'Success' if j==3 else 'Failure',21,teal if j==3 else grey,True)
                        T(312+160*j,y+15,frac,21,ink)
                else:
                    for x,v in [(383,('7/8','1/2')[i]),(744,('1/8','1/2')[i])]:
                        R(x-114,y-36,228,72,mint if x>500 else light)
                        T(x,y,v,28,ink,True)
            if k==2:
                T(383,120,'y − 1 failures',25,ink,True)
                T(744,120,'One success',25,teal,True)
            else:T(480,120,'One attempt' if not k else 'A wait of four attempts',25,ink,True)
        elif k==3:
            T(480,110,'Likelihood ratio   ·   new over old',25,ink,True)
            for j in range(7):
                x=140+j*100
                ratio=4*(4/7)**j
                h=48*ratio
                T(x+31,399,j+1,21,grey)
                if 7*t>j:
                    R(x,380-h,63,h,teal if j<3 else blue)
                    if j<4:T(x+31,380-h-18,f'{ratio:.2f}',20,ink)
            L([(113,380),(844,380)],ink)
            L([(113,332),(844,332)],gold,2)
            T(82,332,'1',22,gold,True)
            T(480,430,'Attempt number',21,grey)
        else:
            T(480,128,'Same waits, different order',25,ink,True)
            for i,vals in enumerate([[1,3,1,2],[1,1,2,3]]):
                for j,v in enumerate(vals):
                    x=230+j*160
                    y=222+i*127
                    if i==1 and t<j*.25:continue
                    R(x-60,y-47,120,94,[light,mint,pale,peach][v])
                    T(x,y,v,34,ink,True)
    elif tag=='errors':
        if k in (5,6):
            T(480,126,'Likelihood ratio   ·   new over old',26,ink,True)
            for j in range(6):
                x=193+110*j
                ratio=4*(4/7)**j
                R(x,382-50*ratio,69,50*ratio,blue)
                T(x+34,407,j+1,22)
            L([(164,382),(860,382)],ink)
            if k==6 or t:
                L([(164,282),(164+696*(1 if k==6 else t),282)],gold,4)
                T(126,282,'2',26,gold,True)
            T(126,182,'4',24,ink)
            T(480,442,'Attempt number',23,ink,True)
            return
        n=3-int(k==7 and t>=.45)
        for i in range(2):
            y=225+i*164
            p=[1/8,1/2][i]
            T(130,y-50,['Old','New'][i],25,ink,True)
            L([(208,y),(853,y)],ink)
            for j in range(8):
                h=p*(1-p)**j*206
                color=[blue,teal][i]
                if k>=2:
                    active=(j<n)==(i==0)
                    if active and (i==0 or k>=3):color=gold
                R(219+80*j,y-h,57,h,color)
                T(247+80*j,y+19,j+1,22,ink)
            if k>=2 and (i==0 or k>=3):
                T(125,y-15,['False alarm','Miss'][i],20,gold,True)
        T(480,432,'Attempt number   ·   first eight values',21,grey)
        if k>=1:
            x=208+80*n
            L([(x,117),(x,389)],ink,3)
            T(x-67,120,'← New',21,teal,True)
            T(x+63,120,'Old →',21,blue,True)
    elif tag in ('clock','edge'):
        if tag=='clock' and k<=1:
            T(480,126,'Delivery times',26,ink,True)
            L([(110,310),(858,310)],ink)
            for j in range(5):
                x=124+176*j
                T(x,345,j,22,grey)
                L([(x,304),(x,316)],grey)
            deadline=124+352*(t if k==0 else 1)
            for j,x in enumerate([.3,.5,1.1,1.5,3,3,3,3]):
                D(124+x*176,284-28*max(0,j-4),11,teal if 124+x*176<=deadline else grey)
            L([(deadline,158),(deadline,309)],gold,3)
            T(deadline+80,177,'Deadline',22,gold,True)
            T(480,402,'Delay in seconds',25,grey)
            return
        x0=176
        L([(x0,116),(x0,374),(868,374)],ink)
        T(90,120,'CDF',22,ink,True)
        for v,h in [('0',374),('½',258),('1',142)]:
            T(148,h,v,22,grey)
            if h!=374:
                for i in range(29):
                    L([(178+i*23,h),(190+i*23,h)],'#cedbe4',1)
        for j in range(5):
            x=x0+167*j
            T(x,396,j,21,grey)
        T(495,432,'Delay in seconds',21,grey)
        L([(x0,374),(510,258)],blue,5)
        if tag=='clock' and k==2:
            T(655,207,'Next?',27,gold,True)
            return
        L([(510,258),(677,258)],blue,5)
        D(677,258,8,blue)
        D(677,258,5,'white')
        L([(677,142),(847,142)],blue,5)
        D(677,142,9,blue)
        if tag=='clock' and k==4:
            for x,y,v in [(343,316,'a'),(593,258,'b')]:
                L([(x,374),(x,y)],teal,3)
                D(x,y,8,teal)
                T(x-13,y-26,v,21,teal,True)
            L([(273,316),(273,258)],gold,5)
            T(276,235,'Increase',20,gold,True)
        if tag=='edge':
            if k==1 or k==2:
                D(510+146*(t if k==1 else 1),258,9,teal)
                T(534,216,'From the left',21,teal,True)
            if k==3:
                L([(705,258),(705,258-116*t)],gold,4)
                T(764,206,'Jump',22,gold,True)
            if k==4:
                D(842-153*t,142,9,teal)
                T(775,190,'From the right',21,teal,True)
    else:
        raise ValueError(art)
