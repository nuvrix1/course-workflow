"""Show how the same nine spinner outcomes get regrouped without losing mass."""
from board import *


def smooth(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)


def number(n):
    return str(n).replace('-', '−')


def spin(b,k,t):
    txt=b.text
    if k==0:
        for i in range(2):
            x,y=285+390*i,255
            for j,color in enumerate([pale,mint,peach]):
                a=120*j-150
                b.d.pieslice((x-113,y-113,x+113,y+113),a,a+120,fill=color,outline='white',width=4)
                u=math.radians(a+60)
                txt(x+79*math.cos(u),y+79*math.sin(u),j+1,35,ink,True)
            angle=math.radians(-90+(720+i*120)*smooth(t))
            b.line([(x,y),(x+54*math.cos(angle),y+54*math.sin(angle))],ink,7)
            b.dot(x,y,9,ink)
            txt(x,412,'First' if i==0 else 'Second',26,grey)
        txt(480,255,'−',55,ink,True)
    elif k<=3:
        # Pick out the three ties, the unique high score and the other
        # diagonals on the stationary board. Each bar grows in place.
        # Moving labeled blocks across the table obscured the scores.
        def collected(score):
            if k<2:return 0
            if k>2:return 1
            return smooth(t*3-[2,2,0,2,1][score+2])
        txt(284,125,'Second',22,grey)
        txt(82,293,'First',22,grey)
        for i in range(3):
            x,y=207+77*i,217+77*i
            txt(x,165,i+1,24,ink,True)
            txt(145,y,i+1,24,ink,True)
            for j in range(3):
                a=207+77*j
                v=i-j
                color=mint if v==0 and (k>1 or t>i*.2) else peach if v==2 and (k>1 or t>.74) else light
                b.rect(a-36,y-36,72,72,color)
                if k==2 and 0<collected(v)<1:
                    b.d.rectangle((a-33,y-33,a+33,y+33),outline=teal if v==0 else gold if v==2 else blue,width=5)
                txt(a,y,number(v),27,ink,True)
        if k==1:
            if t>.56:txt(657,232,'Tie',29,teal,True)
            if t>.74:txt(657,338,'Lead of two',29,gold,True)
        else:
            txt(660,126,'Score',24,grey)
            b.line([(451,375),(869,375)],ink,3)
            for j,count in enumerate([1,2,3,2,1]):
                x=494+j*83
                txt(x,408,number(j-2),24,ink)
                amount=collected(j-2)
                if amount==0:continue
                for n in range(count):
                    base=371-n*54
                    fraction=max(0,min(1,count*amount-n))
                    if fraction:
                        b.rect(x-32,base-50*fraction,64,50*fraction,teal if j==2 else gold if j==4 else blue)
                    if amount==1:
                        txt(x,base-25,'1/9',24,'white',True,on="!one ninth" if k==2 else None)
    else:
        txt(480,132,'Three possible scores',28,ink,True)
        b.line([(158,381),(802,381)],ink,3)
        for j,mass in enumerate([1,2,1]):
            x=256+224*j
            for i in range(mass):
                if t>=j*.15:
                    b.rect(x-65,309-73*i,130,68,pale,blue)
                    txt(x,343-73*i,'c',36,blue,True)
            txt(x,411,j,26,ink)


def weight(b,x,y,color=blue,lab=None,r=19):
    b.dot(x,y,r,color)
    if lab is not None:b.text(x,y,lab,r,'white',True)


def fulcrum(b,x,y):
    b.d.polygon([(x,y),(x-26,y+45),(x+26,y+45)],fill=ink)


def balance(b,k,t):
    txt=b.text
    if k==4:
        txt(480,135,'Four equal chances',26,grey)
        for i,lab in enumerate(('1','2','4','m')):
            weight(b,224+i*172,225,teal if i==3 else blue,lab,38)
        txt(480,385,'Mean  3',31,ink,True)
        return
    txt(480,124, 'Nine equally likely outcomes',26,grey)
    change=smooth(t) if k==2 else int(k>2)
    for j,count in enumerate([1,2,3,2,1]):
        x=480+(j-2)*159
        txt(x,403,number(j-2),28,ink,True)
        for i in range(count):
            if k==0 and t<.11*(j+i):continue
            if j==0 and k>=2:
                weight(b,x+636*change,302-43*change-120*math.sin(math.pi*change),gold)
            else:
                weight(b,x,302-i*43)
    b.line([(87,326),(873,326)],ink,4)
    if k:
        fulcrum(b,480+159*4/9*(smooth(t) if k==3 else 0),326)
        if k==2 and t>.55:
            b.line([(851,225),(851,300)],gold,4)
            b.line([(840,284),(851,300),(862,284)],gold,4)


def clip(b,k,t):
    txt=b.text
    txt(480,128, 'Score' if k in (0,4) else 'Payout',27,grey)
    b.line([(90,383),(873,383)],ink,3)
    for j,count in enumerate([1,2,3,2,1]):
        x=480+(j-2)*153
        txt(x,413,number(j-2),26,grey if j<2 and k in (1,2,3) else ink)
        for i in range(count):
            f=0
            # Move the pair first and place the remaining block above it.
            # On the way back reverse that order. Lift before sliding and
            # slide away before lowering, so none of the values cross.
            if k in (1,4):
                progress=t if k==1 else max(0,1-t*1.5)
                f=max(0,min(1,2*progress-(1 if j==0 else 0)))
            elif k in (2,3):
                f=1
            shift=(5 if j==0 else 3) if j<2 else 0
            a=x+(480-x)*smooth((f-.35)/.65) if j<2 else x
            y=363-36*(i+shift*smooth(f/.65))
            color=gold if j<2 else teal if j==2 else blue
            b.rect(a-43,y-16,86,32,color)
            txt(a,y,'1/9',23,'white',True)
        if k==3 and j>=2:
            txt(x,218 if j!=2 else 129,('','2 × 1','1 × 2')[j-2],24,ink,True)
        if k==4 and t>=(2+(j+1)/5)/3-1e-5:
            txt(x,209,'→ '+str(max(0,j-2)),24,blue if j>2 else teal,True)


def spread(b,k,t):
    txt=b.text
    if k<=1:
        for row in range(2):
            y=219+165*row
            txt(144,y-34,'Always zero' if not row else 'Spinners',25,ink,True)
            b.line([(266,y),(869,y)],grey,3)
            values=[0]*9 if not row else [-2,-1,-1,0,0,0,1,1,2]
            for i,val in enumerate(values):
                # Stack equal scores at exactly the same horizontal coordinate.
                if not row:
                    x=564
                    weight(b,x,y-6-i*11,teal,r=5)
                else:
                    x=564+131*val
                    weight(b,x,y-17-(i-values.index(val))*30,blue if val else teal,r=14)
            for j in range(-2,3):
                txt(564+j*131,y+25,number(j),22,grey)
            if k==1 and row and t>.25:
                for j in (-2,2):
                    b.line([(564,270),(564+j*131,270)],gold,4)
                    b.line([(564+j*131,261),(564+j*131,279)],gold,4)
    elif k==2:
        txt(480,127,'Squared distances',26,ink,True)
        for i,x in enumerate([-2,-1,-1,0,0,0,1,1,2]):
            a=136+86*i
            if t>i*.09:
                if x:
                    for j in range(x*x):
                        b.rect(a-30,317-40*j,60,37,peach if abs(x)==2 else pale)
                        txt(a,336-40*j,'1',21,ink)
                else:
                    txt(a,336,'0',21,grey)
            txt(a,401,number(x),26,ink,True)
        b.line([(90,369),(870,369)],ink,3)
    elif k==3:
        txt(480,139,'Average each term',29,ink,True)
        for i,(term,avg) in enumerate([('X²','E[X²]'),('−2μX','−2μ²'),('+ μ²','+ μ²')]):
            x=241+i*239
            b.rect(x-96,184,192,72,light)
            txt(x,220,term,36,ink,True)
            if t>=.24*i:
                txt(x,295,'↓',32,grey)
                b.rect(x-96,334,192,72,mint if i==0 else peach)
                txt(x,370,avg,34,ink,True)
    elif k==4:
        txt(480,143,'Distance from the center',28,ink,True)
        b.rect(244,207,181,181,pale,blue)
        txt(334,297,'score²',30,blue,True)
        txt(474,297,'→',33,ink)
        w=181*smooth(t)
        b.line([(533,297),(533+w,297)],teal,6)
        for x in (533,533+w):
            b.line([(x,285),(x,309)],teal,4)
        txt(623,338,'score',29,teal,True)
    else:
        for i in range(2):
            y=213+175*i
            a=1 if not i else 1+.45*smooth(2*t)
            x=411 if not i else 411+106*smooth(2*t-.85)
            b.line([(102,y),(871,y)],ink,3)
            for j in range(-2,3):
                weight(b,x+116*j*a,y-20,teal if j==0 else blue)
            txt(480,y-83,'Original' if not i else 'Rescaled and shifted',25,grey)
            fulcrum(b,x,y)


def ticket(b,k,t):
    txt=b.text
    txt(480,127,'Nine equally likely plays',28,ink,True)
    for i in range(9):
        x=113+92*i
        n=(0,0,0,0,0,0,1,1,2)[i]
        color=teal if n else grey
        txt(x,186,n,25,color,True)
        for j in range(n):
            weight(b,x,265-43*j,teal)
        if k<=2 or i<6:
            if k in (0,3) or t>=.089*i:
                b.rect(x-39,309,78,60,peach)
                txt(x,339,'−½' if k<=2 else '−d',25,gold,True)
    b.line([(65,292),(895,292)],ink,3)
    txt(480,411,'Entry fee' if k<=2 else 'Penalty on a zero payout',26,gold,True)


def draw(b, art, t):
    name, stage = art.split()
    {"spin":spin,"balance":balance,"clip":clip,"spread":spread,"ticket":ticket}[name](b,int(stage),t)
