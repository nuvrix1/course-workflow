"""Illustrations for the sensor, deadline and message examples."""
from board import *


def sensor(b,alarm,k,t):
    x=lambda v: round(130+310*v)
    y=lambda d: round(365-111*d)
    L,T,R,D=b.line,b.text,b.rect,b.dot
    def fill_area(a,r,h,end,c):
        b.d.polygon([(x(a),y(0)),(x(a),y(h)),(x(r),y(end)),(x(r),y(0))],fill=c)
    # Renormalization stays on fixed axes during both comparisons.
    if alarm:
        a=.25 if k<=2 else .25+.55*t if k==3 else .8
        if k in (1,3,4):
            r=a+(1-a)*(t if k==1 else 1)
            fill_area(a,r,.5,.5,pale)
        if k in (2,3,4,5):
            r=a*t if k==2 else a
            fill_area(0,r,0,2*r,peach)
        L([(x(a),y(0)+38),(x(1),y(0)+38)],teal,7)
        T((x(a)+x(1))/2,y(0)+64,"Alarm",23,teal,True)
        L([(x(a),y(0)),(x(a),y(2*a))],grey,3)
    else:
        if k==3:
            L([(x(.25),y(0)+38),(x(.25+.75*t),y(0)+38)],teal,7)
            T((x(.25)+x(1))/2,y(0)+64,"Alarm",23,teal,True)
        if k==4:
            T(578,161,"Prior odds   5 to 1",24,ink,True)
        if k==5:
            T(578,161,"Prior odds   5 to 1",24,ink,True)
            if t>.25:T(578,208,"Largest ratio   4",24,gold,True)
            if t>.78:T(578,251,"No alarms",24,teal,True)
    L([(x(0),y(2.2)),(x(0),y(0)),(x(2.12),y(0))],ink,3)
    T(117,112,'Density',22,ink,True)
    for d in [.5,1,2]:
        L([(x(0)-8,y(d)),(x(0),y(d))],ink,2)
        T(94,y(d),str(d),22,ink)
    ticks=[(0,"0"),(1,"1"),(2,"2")]
    if not alarm and k<=2:
        v=1.5 if k==0 else 1.5-.75*t if k==1 else .75
        L([(x(v),y(1.75)),(x(v),y(0))],grey,3)
        ticks.append((v,f"{v:.2f}" if k!=0 else '1.5'))
        if k==2:
            D(x(v),y(.5),9,blue)
            D(x(v),y(2*v),9,gold)
    if (not alarm and k==3) or (alarm and k<=2):ticks.append((.25,'¼'))
    if alarm and k>=3:ticks.append((a,'a' if k<5 else '0.8'))
    for v,z in ticks:
        if z!='1' or all(o[1]=='1' or abs(o[0]-1)>.155 for o in ticks):
            T(x(v),y(0)+17,z,21,ink,on="!eight tenths" if z=="0.8" else None)
    T(846,y(0)+10,'Volts',24,ink,True)
    # Support edges are discontinuities, not positive vertical densities.
    L([(x(0),y(.5)),(x(2),y(.5))],blue,5)
    L([(x(0),y(0)),(x(1),y(2))],gold,5)
    L([(x(1),y(0)),(x(2),y(0))],gold,4)
    for d in range(10):
        L([(x(1),y(2-.2*d)),(x(1),y(1.94-.2*d))],gold,2)
    for i,(c,z) in enumerate([(blue,'Normal'),(gold,'Fault')]):
        yy=130+i*45
        L([(735,yy),(773,yy)],c,5)
        T(843,yy,z,25,c,True)
    if alarm and k in (1,3,4):
        R(547,218,31,24,pale,blue)
        T(672,231,'False alarm',23,blue,True)
    if alarm and k in (2,3,4,5):
        R(547,259,31,24,peach,gold)
        T(624,272,'Miss',23,gold,True)


def deadlines(b,k,t):
    L,T,R,D=b.line,b.text,b.rect,b.dot
    x0,y0=190,397
    x1,y1=480,215
    x2,y2=372,311
    if k==5:
        y1=int(y1-106*t)
    if k>=1 and k!=4:
        R(x0,y1,(x1-x0)*(t if k==1 else 1),y0-y1,mint)
    if k==2:
        R(x0,y1,(x2-x0)*min(1,2*t),y0-y1,peach)
        R(x0,y0-(y0-y2)*max(0,2*t-1),x1-x0,(y0-y2)*max(0,2*t-1),peach)
        if t>.76:R(x0,y2,x2-x0,y0-y2,'#f8b38a')
    if k==3:
        R(x0,y1,x2-x0,y0-y1,light)
        R(x0,y2,x1-x0,y0-y2,light)
        if t<.7:R(x0,y2,x2-x0,y0-y2,'#f8b38a')
    L([(x0,109),(x0,y0),(594,y0)],ink)
    T(128,131,'Y',25,ink,True)
    T(603,419,'X',25,ink,True)
    for xx,z in [(x1,'u'),(x2,'a')]:
        if xx==x2 and k not in (2,3,4):continue
        L([(xx,116),(xx,y0)],grey,2)
        T(xx,421,z,23,ink,True)
    for yy,z in [(y1,'v'),(y2,'b')]:
        if yy==y2 and k not in (2,3,4):continue
        L([(x0,yy),(582,yy)],grey,2)
        T(161,yy,z,23,ink,True)
    for i,(xx,yy) in enumerate([(219,372),(248,239),(278,182),(288,335),(321,275),(350,354),(435,280),(509,215),(542,379),(394,147),(419,333),(558,183),(454,250),(390,299),(491,289),(271,142)]):
        if k==4 or (k==0 and i/16>t):continue
        selected=xx<=x1 and yy>=y1 and (k<2 or k==5 or (xx>x2 and yy<y2))
        D(xx,yy,7,teal if k>0 and selected else grey)
    if k in (3,4):
        for i,(xx,yy,sign,val) in enumerate([(x1,y1,'+','1'),(x2,y1,'−','0.6'),(x1,y2,'−','0.6'),(x2,y2,'+','0')]):
            if i>t*4:continue
            c=teal if sign=='+' else gold
            D(xx,yy,7,c)
            xtext=xx+(-35 if xx==x2 else 35)
            T(xtext,yy-20,val if k==4 else sign,24,c,True)
    notes=[('Deadlines','X by u','Y by v'),('Both on time','X ≤ u','Y ≤ v'),('Remove strips','X ≤ a','Y ≤ b'),('Keep','a < X ≤ u','b < Y ≤ v'),('Candidate CDF','Check the','rectangle'),('First report','X ≤ u','Any Y')][k]
    for i,z in enumerate(notes):
        T(762,195+58*i,z,28 if i==0 else 26,ink if i==0 else teal,i==0,290)


def delay_regions(b,k,t):
    """Compare joint events. Reveal the union only after the prediction."""
    L,T,R,D=b.line,b.text,b.rect,b.dot
    for i,x in enumerate((118,548)):
        R(x,156,272,236,light)
        if i==0:
            scale=t if k==5 else 1.
            if scale:R(x,276,round(116*scale),116,mint)
        elif k==6 and t:
            # The common region has the same extent and color in both plots.
            R(x,156,round(116*min(1,t*2)),236,pale)
            if t>.5:
                w=round(272*(t*2-1))
                R(x,276,w,116,peach)
                R(x,276,min(w,116),116,mint)
        L([(x,149),(x,392),(x+282,392)],ink)
        L([(x+116,156),(x+116,392)],grey,2)
        L([(x,276),(x+272,276)],grey,2)
        T(x-27,276,'c',22)
        T(x+116,416,'c',22)
        T(x-22,158,'Y',23,ink,True)
        T(x+278,416,'X',23,ink,True)
        T(x+136,119,'Larger delay ≤ c' if not i else 'Smaller delay ≤ c',25,ink,True)
        if (not i and (k==6 or t==1)) or (i and k==6 and t==1):
            T(x+58,334,'Both',23,teal,True)
        if i and k==6 and t==1:
            T(x+58,216,'X only',22,blue,True)
            T(x+194,334,'Y only',22,ink,True)


def lattice(b,column,k,t):
    L,T,R,D=b.line,b.text,b.rect,b.dot
    if column and k>=5:return delay_regions(b,k,t)
    T(433,114,'Slot   j',22,grey,True)
    T(110,151,'Blocks   i',22,grey,True)
    row_three=column and k==0 and 0<t<.625
    slot_five=column and (k>0 or t>.75)
    forbidden=column and k==4 and t>.5
    for j in range(1,11):
        xx=159+50*j
        if slot_five and j==5:R(xx-23,132,46,34,mint)
        T(xx,151,j,22,teal if slot_five and j==5 else ink,True)
    for i in range(1,6):
        yy=143+i*50
        T(111,yy,i,25,ink,True)
        for j in range(1,11):
            xx=159+50*j
            on=j<=2*i
            show=on and (column or k>0 or i<3 or (i==3 and j<=6*t))
            c=light if show else 'white'
            if not column and k==0 and i==3:c='white'
            if not column and k==1 and i==3 and j<=6*t:c=mint
            if not column and k==2 and show and i<=(t*6):c=pale
            if not column and k in (3,4,5) and show:c=mint if i<=(t*6) or k!=3 else pale
            if row_three and i==3 and on and j<=12*t:c=mint
            if column and 1<=k<5 and j==5 and on:
                if k!=1 or i-2<=3*t:c=mint
                if i==3 and k==3:c=peach
            if column and k==4 and i==1 and on and j<=4*t:c=pale
            if forbidden and i==1 and j==5:c=peach
            R(xx-23,yy-23,46,46,c)
            if show and (column or k>0 or i<3):
                D(xx,yy,8 if c==mint else 6,teal if c==mint else gold if c==peach else blue if c==pale else grey)
            if forbidden and i==1 and j==5:T(xx,yy,'×',31,gold,True)
        if k>=2 and not column:
            if i==1:T(797,151,'Cell mass' if k==2 else 'Row mass',22,grey,True)
            if i<=6*t or k>=4:
                label=(str(2*i)+' × ' if k>=3 else '')+'c/'+str(4**i)
                T(797,yy,label,23,ink,True,211)
    T(110,431,'⋮',24,grey)
    if column:
        if k>1 or k==1 and t==1:T(410,432,'⋮',23,teal,True)
        if row_three:T(796,241,'3 blocks',25,teal,True)
        if slot_five:T(796,241,'Slot 5',25,teal,True)
        if k==3:T(796,297,'× ¼ per row',24,ink)
        if k==4 and t>0:T(796,297,'1 block',25,blue,True)


def draw(b,art,t):
    kind,k=art.split()
    k=int(k)
    if kind in ('sensor','alarm'):sensor(b,kind=='alarm',k,t)
    elif kind=='plane':deadlines(b,k,t)
    elif kind in ('cells','slice'):lattice(b,kind=='slice',k,t)
    else:raise ValueError(art)
