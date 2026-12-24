"""Animations for count experiments, likelihood, tail bounds and coverage."""
from board import *

def draw(b, art, t):
    kind, stage=art.split()
    k=int(stage)
    L,R,T,D=b.line,b.rect,b.text,b.dot

    def axes(x,y,w):
        L([(x,y),(x+w,y)],ink,3)

    def bars(rate,limit,x,y,dx,scale,shade):
        for i in range(limit):
            v=rate**i*math.exp(-rate)/math.factorial(i)
            h=scale*v
            R(x+dx*i+5,y-h,dx-10,h,shade(i))
            T(x+dx*(i+.5),y+20,i,19,grey)
        axes(x,y,limit*dx)

    if kind=='tiles':
        if k==0:
            for i,n in enumerate([1,2,0]):
                x=103+i*262
                R(x,148,220,220,light,blue)
                for j in range(n):
                    if t*3>=i+j*.5:
                        D(x+100+(-1)**j*36,238+65*j,11,gold)
                T(x+110,404,['One flaw','Two flaws','Clean'][i],26,ink,True)
        elif k<3:
            for i in range(100):
                active=i<t*100 if k==1 else True
                R(146+(i%10)*32,111+(i//10)*32,29,29,mint if active else light)
            T(686,188,'100 patches',30,ink,True)
            T(686,246,'Each clean with',24,grey)
            T(686,285,'probability 0.99',25,teal,True)
            if k==2:T(686,376,'All clean?',29,ink,True)
        else:
            rate=1+t if k==4 else 1
            T(480,129,'Poisson count   ·   mean '+f'{rate:.1f}',27,ink,True)
            bars(rate,8,146,382,83,560,lambda i:teal if i==0 else blue)
            T(480,435,'Number of flaws',20,grey)
    elif kind=='fit':
        if k<2:
            for i,n in enumerate([0,1,8]):
                x=103+i*262
                R(x,148,220,220,pale if k==1 and i==0 else light,blue)
                for j in range(n):
                    if k>0 or j<=8*t:D(x+34+(73*j)%165,184+(51*j)%159,8,gold)
                T(x+110,405,n,30,blue if i else teal,True)
            if k==1:T(480,119,'Independent tiles  ·  same mean',23,ink,True)
        elif k<=3:
            Y=lambda r:374-208*math.exp(-3*(r-3))*(r/3)**9
            T(480,121,'Likelihood of the three counts',25,ink,True)
            axes(102,374,744)
            for i in range(9):
                T(102+i*93,397,i,21,grey)
            L([(102+j*3,Y(j/31)) for j in range(249)],blue,5)
            T(480,432,'Candidate mean per tile',21,grey)
            if k==3:
                L([(381,374),(381,166)],teal,3)
                D(381,166,10,teal)
                T(480,173,'Peak',25,teal,True)
        else:
            T(480,141,'Five independent tests',27,ink,True)
            for j in range(5):
                x=176+j*152
                pass_=j in (1,4)
                if k==5 and j<4:
                    pass_=j==min(3,int(4*t))
                R(x-68,214,136,96,mint if pass_ else light,teal if pass_ else grey)
                T(x,262,'Pass' if pass_ else 'Fail',25,teal if pass_ else grey,True)
                T(x,184,j+1,22,grey)
            if k==5:
                L([(716,334),(846,334)],gold,5)
                T(480,392,'Stop at the second pass',27,gold,True)
            else:T(480,389,'Two passes, three failures',26,blue,True)
    elif kind=='budget':
        if k<=1:
            T(480,120,'36 flaws   ·   12 equally likely cases',25,ink,True)
            for i in range(12):
                x=135+61*i
                R(x-24,164,48,225,light)
                T(x,414,i+1,20,grey)
            for j in range(36):
                x,y=135+61*(j%12),376-25*(j//12)
                if k:
                    x=x*(1-t)+t*(135+61*(j//9))
                    y=y*(1-t)+t*(376-25*(j%9))
                D(x,y,10,teal if k else blue)
            L([(101,164),(849,164)],gold,3)
            T(78,164,'9',23,gold,True)
        else:
            T(480,133,'Distance from the mean',26,ink,True)
            axes(117,303,726)
            for i in range(-3,10):
                x=120+60*(i+3)
                T(x,334,i,20,grey)
                L([(x,297),(x,309)],ink,2)
            R(119,285,177,16,light)
            T(204,384,'Impossible',20,grey)
            D(480,303,10,blue)
            T(480,384,'Mean',23,blue,True)
            L([(480,240),(480+360*(t if k==2 else 1),240)],gold,4)
            if k>2 or t>.8:
                T(662,205,'6 units',24,gold,True)
                D(840,303,10,gold)
                L([(840,236),(840,286)],gold,3)
            if k==3:T(785,384,'Upper tail →',21,gold,True)
    elif kind=='avg':
        if k<=1:
            for i,n in enumerate([4,16]):
                cy=176+i*176
                for j in range(n):
                    if k==0 and j>n*t:continue
                    R(90+42*j,cy-18,35,36,pale,blue)
                    T(108+42*j,cy,[2,4,1,6,0,3,4,2,1,3,5,4,2,4,3,2][j],23,ink,True)
                T(216,cy+65,str(n)+' independent tiles',21,grey)
                if k==1:
                    T(827,cy,'3.25' if i==0 else '2.88',27,ink,True)
            if k==1:T(827,122,'Average',21,grey)
        else:
            T(480,123,'Standard deviation of the average',26,ink,True)
            for i,n in enumerate([1,4,16]):
                y=190+i*90
                span=252/math.sqrt(n)
                T(139,y,'n = '+str(n),23,ink,True)
                R(553-span,y-21,span*2,42,pale)
                L([(553-span,y),(553+span,y)],blue,4)
                D(553,y,7,teal)
            T(553,429,'Mean',21,teal,True)
            if k>=3:
                for x in [449,657]:
                    L([(x,153),(x,153+248*(t if k==3 else 1))],gold,3)
                if t>.5 or k==4:T(786,413,'Fixed tolerance',20,gold,True)
    elif kind=='alarm':
        T(264,123,'Calibrated  ·  mean 1',23,blue,True)
        T(697,123,'Misaligned  ·  mean 4',23,teal,True)
        for i,rate in enumerate([1,4]):
            x=55+i*428
            threshold=4 if k==4 and t>.48 else 3
            def shade(n):
                if k<2 and n==2:return gold
                if k>=3 and ((n>=threshold)==(i==0)):return gold
                return [blue,teal][i]
            bars(rate,9,x,350,46,490,shade)
            if k>=2:
                xx=x+46*threshold
                L([(xx,154),(xx,350)],ink,3)
                T(xx+68,174,'Stop →',19,ink,True)
            T(x+207,412,['False alarm','Miss'][i] if k>=3 else 'Flaws',24,gold if k>=3 else grey,k>=3)
    elif kind=='ci':
        T(483,125,'True pass probability',23,blue,True)
        for i,dx in enumerate([-89,38,-24,166,60,-48]):
            cy=173+i*42
            T(121,cy,'Run '+str(i+1),20,grey)
            w=0 if k==0 else 105*t if k==1 else 105+82*t if k==4 else 105
            color=ink if k==0 else teal if abs(dx)<=w else gold
            L([(483+dx-w,cy),(483+dx+w,cy)],color,5)
            D(483+dx,cy,8,color)
        L([(483,146),(483,404)],blue,3)
        T(480,433,'Measured pass proportion',21,grey)
    else:
        raise ValueError(art)
