def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption, axes,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L,D=b.text,b.line,b.dot
    if scene in ("pair","model","average","estimate"):
        for j in range(2):
            y=173+108*j
            col=(blue,teal)[j]
            panel(b,249,y,265,76,("A    20 °C","B    26.5 °C")[j],(pale,mint)[j],col,31)
            if scene in ("model","average"):
                T(644,y,("Error SD    2 °C","Error SD    3 °C")[j],30,col,True)
            else:
                arrow(b,387,y,597,225,grey)
                if scene=="estimate":
                    T(468,y+(-16 if j==0 else 16),("× 9/13","× 4/13")[j],26,col,True)
        if scene=="average":
            T(480,395,"Equal weights?",30,ink,True)
        if scene in ("pair","estimate"):
            panel(b,737,225,260,100,"? °C" if scene=="estimate" else "?",light,ink,36)
            if scene=="estimate":
                L([(174,382),(786,382)])
                for i in range(7):
                    x=175+92*i
                    L([(x,375),(x,390)])
                    T(x,415,20+i,25)
                for i,col in [(0,blue),(6.5,teal)]:D(175+92*i,382,9,col)
        return
    if scene in ("weights","error","square","share","guess","common"):
        shared=scene in ("share","guess","common")
        for i in range(2):
            y=177+i*130
            T(118,y,"AB"[i],33,ink,True)
            panel(b,247,y,133,78,"θ",pale,blue,41)
            T(339,y,"+",33,ink,True)
            v="U" if not i or shared else "V"
            panel(b,424,y,119,78,v,mint,teal,37)
            if shared and i:
                T(513,y,"+",33,ink,True)
                panel(b,593,y,106,78,"D",peach,gold,36)
            if not shared:
                T(657,y,("×  w","×  (1 − w)")[i],32,ink,True)
            elif scene=="common":
                T(768,y,("× w","× (1 − w)")[i],29,ink,True)
        T(480,413,{"weights":"Weights add to 1","error":"Only the errors remain",
                   "square":"Var(U) = 4       Var(V) = 9","share":"Var(U) = 4       Var(D) = 5",
                   "guess":"Does B still help?","common":"Both readings contain U"}[scene],29,ink,True)
        return
    if scene not in ("half","curve","best","final","compare"):raise ValueError(scene)
    x,y=127,391
    def pt(w,v):return x+w*392,y-v*27
    axes(b,x,y,392,248,"w","MSE",[(0,0),(196,"0.5"),(392,1)],[(108,4),(243,9)])
    def plot(shared,color,end=1):
        points=[]
        for i in range(101):
            z=i*end/100
            points.append(pt(z,4+5*(1-z)**2 if shared else 4*z*z+9*(1-z)**2))
        L(points,color,5)
    if scene not in ("half","final"):plot(False,blue)
    if scene in ("final","compare"):plot(True,teal,progress(t) if scene=="final" else 1)
    if scene=="half":
        for w,v in [(.5,3.25),(1,4)]:
            D(*pt(w,v),9,gold)
            T(*pt(w-.01,v+1.2),"Both" if w==.5 else "A only",24,gold,True)
        lines=["Equal weights",("w = 0.5",blue)]
    elif scene=="curve":
        w=.5+progress(t)*.5
        D(*pt(w,4*w*w+9*(1-w)**2),8,gold)
        lines=["Slope",("Where is it zero?",blue)]
    elif scene=="best":
        D(*pt(9/13,36/13),9,gold)
        dash(b,*pt(9/13,0),*pt(9/13,36/13),gold)
        lines=["Independent errors",("Minimum",gold)]
    elif scene=="final":
        if t>.85:D(*pt(1,4),8,gold)
        lines=["Shared error",("U always remains",teal)]
    else:
        D(*pt(9/13,36/13),9,blue)
        D(*pt(1,4),9,teal)
        lines=["Best weight on A",("Independent   9/13",blue),("Shared   1",teal)]
    caption(b,744,180,lines,321)
