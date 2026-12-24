"""Unit 11. Illustrate coverage, hidden dependence, Gaussian slices and limits."""
from board import *


def bell(b,cx,base,spread,height,color,threshold=None):
    pts=[(x,base-height*math.exp(-.5*((x-cx)/spread)**2)) for x in range(100,861,2)]
    if threshold is not None:
        for side in (-1,1):
            segment=[(x,y) for x,y in pts if (x-cx)*side>=threshold]
            if segment:
                b.d.polygon([(segment[0][0],base)]+segment+[(segment[-1][0],base)],fill='#f5b993')
    b.line(pts,color,4)
    b.line([(100,base),(860,base)],grey,2)


def draw(b,art,t):
    name,num=art.split()
    k=int(num)
    T,L,R,D=b.text,b.line,b.rect,b.dot
    if name=='cover':
        if k<=1:
            for i,dx in enumerate([-55,18,-23,-67,1,76,-114,16,49]):
                if k==0 and i>9*t:continue
                y=143+33*i
                x=459+dx
                c=gold if k==1 and abs(dx)>92 and t>.4 else blue
                L([(x-92,y),(x+92,y)],c,4)
                D(x,y,7,c)
            if k==1:
                L([(459,124),(459,433)],teal,3)
                T(459,106,'True fraction',21,teal,True)
                if t>.55:T(151,342,'Miss',24,gold,True)
            T(803,250,'Fresh samples',22,ink,True)
            T(803,286,'One per row',22,grey)
        elif k==2:
            L([(165,126),(165,387),(789,387)])
            T(804,419,'p',26,ink)
            T(119,122,'p(1−p)',21,grey)
            for x,n in [(165,'0'),(465,'½'),(765,'1')]:
                T(x,417,n,26)
            L([(165+6*i,387-965*(i/100)*(1-i/100)) for i in range(max(2,int(101*t)))],blue,5)
            if t>.65:
                L([(165,146),(465,146)],teal,3)
                T(133,149,'¼',24,teal)
                D(465,146,9,teal)
        elif k==3:
            x1=245+98*t
            x2=960-x1
            L([(125,290),(835,290)],grey,3)
            L([(x1,290),(x2,290)],teal,10)
            for x in (x1,480,x2):L([(x,266),(x,309)],teal,4)
            T(480,339,'Sample fraction',24,ink)
            L([(480,231),(480,206),(x2,206),(x2,231)],gold,3)
            T((480+x2)/2,161,'Half-width',24,gold,True)
        elif k==4:
            bell(b,480,367,118,231,blue,1.96*118)
            for i in (-1,1):
                x=480+i*1.96*118
                L([(x,365),(x,277)],gold,3)
                T(x,252,'2.5%',25,gold,True)
                T(x,402,'−a' if i<0 else 'a',26)
        else:
            for i in range(100):
                if i>=max(1,100*t):break
                D(285+42*(i%10),119+33*(i//10),10,gold if i==66 else blue)
            T(773,288,'Rare defects',22,gold,True)
    elif name in ('straighten','cloud') and k>=5:
        axes(b)
        # This is a singular distribution. Every conditional outcome lies
        # on one of the two lines, unlike the earlier Gaussian slices.
        for sign,col in ((1,teal),(-1,gold)):
            L([(128,266+sign*140),(622,266-sign*140)],col,4)
        if name=='straighten':
            for v in [1,2]:
                x=375+95*v
                L([(x,266-54*v),(x,266+54*v)],ink,2)
                for sign,col in ((1,teal),(-1,gold)):D(x,266-sign*54*v,9,col)
                T(x,443,str(v),23,ink,True)
            T(790,174,'At X = 1',23,ink,True)
            T(790,217,'−1 or +1',24,teal,True)
            T(790,300,'At X = 2',23,ink,True)
            T(790,343,'−2 or +2',24,teal,True)
        elif k==5:
            T(788,166,'XY on each branch',23,ink,True)
            T(788,217,'Copy      X²',24,teal,True)
            T(788,337,'Reverse   −X²',24,gold,True)
        else:
            for v in [-1,1]:
                x,y=375+95*v,266-54*v
                for h in range(118,416,18):
                    L([(x,h),(x,h+8)],grey,2)
                for h in range(122,637,18):
                    L([(h,y),(h+8,y)],grey,2)
                T(x,437,'1' if v>0 else '−1',22,ink,True)
                T(91,y,'1' if v>0 else '−1',22,ink,True)
            T(764,173,'Thresholds',24,ink,True)
            T(764,236,'|X| > 1',24,ink,True)
            T(764,299,'|Y| > 1',24,ink,True)
    elif name=='cloud' and k==4:
        for i,x in enumerate([253,704]):
            L([(x-179,282),(x+179,282)],grey,2)
            L([(x,144),(x,431)],grey,2)
            T(x+175,308,'X',21)
            T(x-22,148,'Y',21)
            T(x,110,'Joint Gaussian' if not i else 'Fair switch',25,ink,True)
            if i:
                L([(x-139,402),(x+139,162)],teal,4)
                L([(x-139,162),(x+139,402)],gold,4)
            else:
                for h in [43,88,133]:
                    b.d.ellipse((x-h,282-.85*h,x+h,282+.85*h),outline=blue,width=4)
    elif name=='cloud':
        if k<=1:
            if k==0:
                T(138,266,'X',37,blue,True)
                D(302,266,9,ink)
                L([(170,266),(302,266)],ink)
                for i,y in enumerate([176,351]):
                    c=teal if i==0 else gold
                    L([(302,266),(450,y),(616,y)],c,4)
                    T(533,y-31,'Copy' if i==0 else 'Reverse',24,c,True)
                    T(715,y,'Y = X' if i==0 else 'Y = −X',29,c,True)
                T(310,315,'½ each',23,grey)
            else:
                L([(89,387),(871,387)])
                T(480,418,'Sum',23)
                bell(b,480,387,142,85,blue)
                L([(480,384),(480,384-214*t)],gold,6)
                D(480,384-214*t,10,gold)
                if t>.7:T(480,134,'Half the mass at zero',26,gold,True)
                T(702,267,'Copy branch',23,blue)
        else:
            axes(b)
            for level in [1.1,1.8,2.45]:
                pts=contour(.55,.83,level)
                L(pts[:max(2,round(t*121))] if k==2 else pts,blue,4)
            T(764,190,'Joint Gaussian',23,blue,True)
            T(764,255,'Linear projection',23,grey)
            if k==3:
                L([(237,327),(519,205)],gold,4)
                D(519,205,8,gold)
    elif name in ('ellipse','straighten'):
        isR=name=='straighten'
        slide=t
        residual=isR and (k in (1,2) or (k==0 and slide>=1))
        axes(b,'R' if residual else 'Y')
        if not isR:
            slope=.6
            stdev=.8
        else:
            slope=.6*(1-slide) if k==0 else .6*t if k==3 else 0 if k in (1,2) else .6
            stdev=.8
            if k==4:
                slope=.6*(1-2*t) if t<.5 else 2*t-1
                stdev=math.sqrt(max(0,1-slope*slope))
        if not isR or k or t<.2:
            for level in [.7,1.4,2.1,2.7]:
                L(contour(slope,stdev,level),blue,3)
        else:
            # Move only the centers while asking about the spread.
            for v in (-2,-1,0,1,2):
                xx=375+95*v
                y=266-54*slope*v
                L([(xx,266-54*.6*v),(xx,y)],grey,3)
                D(xx,266-54*.6*v,6,grey)
                D(xx,y,9,teal)
        if not isR and k==0:
            T(765,217,'Above average',23,ink,True)
            L([(480,277),(480+62*t,277)],gold,5)
            return
        if k or not isR:
            lines=[-2,0,2] if isR else [2]
            for x in lines:
                xx=375+95*x
                y=266-54*slope*x
                width=89*stdev
                L([(xx,y-width),(xx,y+width)],gold,5)
                if k>=2 or isR:D(xx,y,9,teal)
                if x:T(xx,437,str(x),22,ink)
            if isR or k>1:L([(109,266+151*slope),(641,266-151*slope)],teal,4)
        if isR:
            T(774,192,['Center each slice','Centered slices','Equal spread','Centers restored','Changing tilt'][k],22,ink,True,286)
            if k in (2,3):
                T(774,267,'Input ρ = 0.6',25,blue,True)
                if k>1:T(774,329,'Slice SD = 0.8',23,gold)
        else:
            T(765,209,'X = 2',26,gold,True)
            if k>=2:T(764,268,'Conditional mean' if k==2 else 'Center = 1.2',24,teal,True)
    elif name=='cube' and k>=6:
        T(562,112,'Another conditional distribution',26,ink,True)
        T(679,207,'Mean   1',25,ink,True)
        T(679,275,'Variance   1',25,ink,True)
        L([(126,146),(126,379),(461,379)],ink)
        T(132,112,'Mass',25,ink,True)
        T(483,403,'Y',25,ink,True)
        for x,p,y in [(203,4,'½'),(391,1,'3')]:
            R(x-40,378-46*p,80,46*p,mint,teal)
            T(x,354-46*p,str(p)+'/5',23,teal,True)
            T(x,407,y,24,ink,True)
        if k==7:T(680,343,'Cubes   ⅛ and 27',25,teal,True)
    elif name=='cube':
        X=lambda x:192+248*x
        Y=lambda y:390-30*y
        L([(135,390),(796,390)])
        L([(192,119),(192,406)])
        T(147,132,'Cube',21)
        T(815,389,'Y',21)
        L([(X(i/100),Y((i/100)**3)) for i in range(207)],blue,5)
        z=0 if k==0 else t if k==1 else 1
        for x in ([1-z,1,1+z] if z else [1]):
            y=x**3
            D(X(x),Y(y),9,teal if x==1 else gold)
            if z in (0,1):T(X(x),424,int(x),22)
        if z>0:
            L([(X(1),Y(1)),(X(1+z),Y(1)),(X(1+z),Y((1+z)**3))],gold,3)
            L([(X(1),Y(1)),(X(1-z),Y(1)),(X(1-z),Y((1-z)**3))],gold,3)
            if z==1:
                T(722,Y(8),'8',24,gold,True)
                T(X(1),Y(1)-34,'1',21,teal,True)
        if k==4:
            L([(192,Y(4)),(702,Y(4))],teal,4)
            T(360,Y(4)-29,'Mean cube',22,teal,True)
    elif name=='shrink':
        if k<=1:factor=1
        elif k==2:factor=1+.3*t
        elif k==3:factor=1.3+.8*t
        else:factor=2.1-1.1*t
        dist=145 if k<4 else 141/factor
        bell(b,480,362,141/factor,108*factor,blue,dist)
        for i in (-1,1):
            x=480+i*dist
            L([(x,164),(x,362)],gold,3)
            title=('μ ' if k<4 else '')+('− ' if i<0 else '+ ')+('ε' if k<4 else '1')
            T(x,401,title,23,gold,True)
        T(480,401,'μ' if k<4 else '0',26)
        T(194,127,'Fixed tolerance' if k<4 else 'Standardized',24,blue,True)
    else:raise ValueError(art)


def axes(b,vertical='Y'):
    b.line([(85,266),(666,266)],grey,2)
    b.line([(375,108),(375,422)],grey,2)
    b.text(655,290,'X',22)
    b.text(349,113,vertical,21)
def contour(slope,sd,level):
    return [(375+95*level*math.cos(z),266-54*level*(slope*math.cos(z)+sd*math.sin(z))) for z in np.linspace(0,math.tau,121)]
