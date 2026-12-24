def draw(b, scene, t):
    from .graphics import (panel, progress, caption, arrow,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line

    def chip(x, y, lot, i, tagged=False, pick=False, faded=False):
        col=grey if faded else (blue,teal)[lot]
        fill=light if faded else (pale,mint)[lot]
        for d in (-25,-8,8,25):
            L([(x+d,y-39),(x+d,y+39)],col,5)
        b.d.rounded_rectangle((x-38,y-31,x+38,y+31),7,fill=fill,outline=col,width=3)
        T(x,y,("L","R")[lot]+str(i+1),29,col,True)
        if tagged:
            b.d.polygon([(x+9,y-31),(x+38,y-31),(x+38,y-2)],gold)
            b.dot(x+28,y-21,4,"white")
        if pick:
            b.d.rounded_rectangle((x-45,y-46,x+45,y+46),9,outline=ink,width=4)
    if scene in ("order","permutations"):
        from itertools import permutations
        T(480,119,"Same three chips",30,ink,True)
        for j,triple in enumerate(permutations((0,1,3))):
            if scene=="order":
                if j: break
            elif j>6*t:continue
            x=(480 if scene=="order" else 256+441*(j%2))
            y=(224 if scene=="order" else 188+104*(j//2))
            for i,v in enumerate(triple):
                chip(x+106*(i-1),y,0,v,v<2)
        if scene=="order":
            for j in range(3):
                if t>=.12+.28*j:
                    T(374+j*106,320,8-j,35,blue,True)
            T(480,395,"Choices before each draw",28)
        return
    if scene in ("union","partition","changed"):
        a,both,c=(6,2,4) if scene!="changed" else (8,0,6)
        T(261,125,"A only",29,blue,True)
        T(480,125,"Both",29,ink,True)
        T(699,125,"B only",29,teal,True)
        for j,(n,col,fill) in enumerate(((a,blue,pale),(both,ink,light),(c,teal,mint))):
            x=261+219*j
            b.rect(x-94,162,188,192,fill,col)
            for k in range(n):
                b.dot(x-51+34*(k%4),214+53*(k//4),12,col)
            if t>.12+j*.18:
                T(x,316,n,34,col,True)
        if scene=="partition":
            if t>.35:
                L([(167,365),(167,378),(574,378),(574,365)],blue,4)
                T(370,411,"All of A",27,blue,True)
            if t>.68:T(704,411,"Extra",27,teal,True)
        else:
            T(480,402,"Each dot is one sample",27,grey)
        return
    moved=scene=="apart" or scene=="move" and t>.44
    tags=((0,0),(1,1) if moved else (0,1))
    for lot in range(2):
        y=196+129*lot
        T(109,y,("Lot L","Lot R")[lot],26,(blue,teal)[lot],True)
        for i in range(4):
            selected=False
            if scene in ("ask","once"): selected=not lot and i!=2
            elif scene=="lot":
                selected=(lot==int(t>.54) and i!=min(3,int((t*2%1)*4)))
            elif scene in ("tags","inspect","overlap","apart"):selected=(lot,i) in tags
            elif scene=="sample":selected=(lot,i) in ((0,0),(1,1),(1,2)) and t>.11+.16*i
            if scene=="overlap" and not lot and i>1 and t>.35:
                b.rect(172+104*i,y-51,96,102,peach)
            chip(220+i*104,y,lot,i,(lot,i) in tags,selected,
                 scene=="overlap" and lot and t>.4)
    if scene=="move" and .44<t<.88:
        arrow(b,379,213,379,305,gold,4)
    if scene in ("ask","once","sample"):
        caption(b,758,173,[("One lot",blue),("or",ink),("Both tags",gold)],280)
    elif scene=="parts":
        caption(b,756,184,["8 chips",("2 lots",teal),"2 tags"],260)
    elif scene=="lot":
        caption(b,758,179,["Choose a lot",("Select three",blue),"Leave one"],285)
    elif scene in ("tags","inspect","overlap"):
        lines={"tags":["Keep both tags",("Choose one more",teal)],
               "inspect":["Third chip",("Also in A?",blue)],
               "overlap":["Third chip",("L3 or L4",gold)]}
        caption(b,760,198,lines[scene],310)
    elif scene in ("move","apart"):
        caption(b,758,184,["One tag per lot" if moved else "Move one tag",
                         ("One lot",blue),("Both tags",gold)],300)
    else: raise ValueError(scene)
