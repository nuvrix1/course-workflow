def draw(b,scene,t):
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, ink,
                                 blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("desk","wait","pair"):
        T(480,129,"Minutes after opening",30,ink,True)
        L([(120,321),(840,321)],ink,4)
        for j in range(5):
            x=120+180*j
            L([(x,314),(x,331)],ink,3)
            T(x,357,15*j,26,ink)
        T(442,257,"15 min",27,blue,True)
        b.rect(360,284,180,22,pale,blue)
        T(279,203,"First arrival",27,blue,True)
        arrow(b,339,224,360,315,blue,4)
        D(360,321,8,blue)
        if scene!="desk":
            x=422+round(284*progress(t))
            if scene=="pair":x=488
            arrow(b,x,278,x,314,teal,4)
            D(x,321,8,teal)
            T(x+92,212,"Second",27,teal,True)
            if scene=="pair":
                L([(360,392),(360,409),(x,409),(x,392)],gold,4)
                T(570,411,"Gap",26,gold,True)
        return

    def plane(x=145,span=246):
        pt=lambda u,v:(x+span*u,396-span*v)
        axes(b,x,396,span,span,"x","y",[(0,0),(span,1)],[(span,1)])
        return pt

    if scene in ("square","transform","fold","gap","corner","remainder"):
        p=plane()
        b.d.polygon([p(0,0),p(0,1),p(1,1)],pale)
        r=0 if scene=="square" else progress(t)
        if scene=="square" or scene in ("fold","transform") and t<1:
            b.d.polygon([p(0,0),p(1,1),p(1-r,r)],mint)
        L([p(0,0),p(0,1),p(1,1),p(0,0)],blue,4)
        if scene=="square":
            L([p(0,0),p(1,0),p(1,1)],teal,4)
            D(*p(.32,.72),9,teal)
            D(*p(.72,.32),9,gold)
        elif scene in ("fold","transform"):
            D(*p(.32,.72),10,teal)
            D(*p(.72-.4*r,.32+.4*r),7,gold)
        else:
            if scene=="corner" and t>.13:
                b.d.polygon([p(0,.25),p(0,1),p(.75,1)],mint)
            if scene=="remainder":
                b.d.polygon([p(0,0),p(0,.25),p(.75,1),p(1,1)],peach)
            L([p(0,.25),p(.75,1)],gold,5)
            T(102,334,"¼",26,gold,True)
            T(328,123,"¾",26,gold,True)
        caption(b,675,195,{"square":["Arrival times",("Two coordinates",blue)],
            "transform":["First and second",("Sum",blue),("Difference",teal)],
            "fold":["Sorted times",("x = earlier",blue),("y = later",teal)],
            "gap":["Boundary",("y = x + ¼",gold)],
            "corner":["No wait",("y − x ≥ ¼",teal)],
            "remainder":["Wait",("y − x < ¼",gold)]}[scene],366)
        return
    if scene in ("map","width","integrate","center","limit","narrow"):
        x=126
        p=lambda s,g:(x+223*s,393-223*g)
        axes(b,x,393,446,223,"s","g",[(0,0),(223,1),(446,2)],[(223,1)])
        b.d.polygon([p(0,0),p(1,1),p(2,0)],pale)
        if scene=="integrate":
            b.d.polygon([p(0,0),p(.25,.25),p(1.75,.25),p(2,0)],peach)
            L([p(.25,.25),p(1.75,.25)],gold,5)
            T(x-28,337,"¼",26,gold,True)
        L([p(0,0),p(1,1),p(2,0),p(0,0)],blue,4)
        if scene=="map":
            for i,pt in enumerate(((0,0),(2,0),(1,1))):
                if t>.38*i:D(*p(*pt),9,gold)
        if scene in ("width","limit","narrow"):
            g={"width":.21+.39*progress(t),"limit":.8+.14*progress(t),
               "narrow":.94-.75*progress(t)}[scene]
            L([p(g,g),p(2-g,g)],gold,7)
            D(*p(g,g),7,gold);D(*p(2-g,g),7,gold)
        if scene=="center":
            for k in range(1,6):
                g=k/6
                L([p(g,g),p(2-g,g)],teal,4)
                D(*p(1,g),6,gold)
            dash(b,*p(1,0),*p(1,1),gold)
            if t:
                a=.48*min(1,2*t)
                z=p(1-a,1/3)
                D(*z,10,blue)
                T(z[0],z[1]+23,"−d",21,blue,True)
            if t>.5:
                z=p(1+.48*(2*t-1),1/3)
                D(*z,10,blue)
                T(z[0],z[1]+23,"+d",21,blue,True)
        caption(b,767,186,{"map":["New coordinates",("s = x + y",blue),("g = y − x",teal)],
            "width":["Fixed gap",("g < s < 2 − g",gold)],
            "integrate":["Small gaps",("0 < g < ¼",gold)],
            "center":["Every slice",("Center at s = 1",gold),("Offset   s − 1",blue)],
            "limit":["Gap near 1",("Possible sums?",ink)],
            "narrow":["Smaller gap",("Wider range",gold)]}[scene],289)
        return
    if scene not in ("floor","twice","normalize","freeze","cut","products","marginal",
                      "conditional","variable","mid","flip","unitarea"):raise ValueError(scene)
    p=plane(114,252)
    b.d.polygon([p(0,0),p(0,1),p(1,1)],pale)
    b.d.polygon([p(0,0),p(1,0),p(1,1)],mint)
    L([p(0,0),p(0,1),p(1,1),p(1,0),p(0,0)],ink,3)
    L([p(0,0),p(1,1)],grey,3)
    if scene in ("floor","twice","normalize"):
        label=("c","2c")
        T(*p(.28,.72),label[0],32,blue,True)
        T(*p(.72,.26),label[1],32,teal,True)
        caption(b,656,186,["Unit square",("Above the line",blue),("Below the line",teal)])
        return
    y=.75 if scene not in ("variable","mid","flip","unitarea") else .5
    if scene=="variable":y=.75-.51*progress(t)
    if scene=="mid":y=.24+.26*progress(t)
    height="y" if scene=="variable" or (scene=="mid" and t<1) else "½" if y==.5 else "¾"
    L([p(0,y),p(1,y)],gold,6)
    D(*p(y,y),8,gold)
    T(65,397-252*y,height,26,gold,True)
    if scene=="freeze":
        caption(b,664,173,["Given y = ¾",("Left density   2/3",blue),("Right density   4/3",teal)])
        return
    x0=544
    total=306
    x=x0+total*y
    T(685,119,"Slice before scaling",26,ink,True)
    b.rect(x0,291,x-x0,96,pale)
    b.rect(x,195,x0+total-x,192,mint)
    axes(b,x0,387,total,196,"x","",[(0,0),(total,1)],[(96,"⅔"),(192,"4/3")])
    L([(x0,291),(x,291)],blue,5)
    L([(x,195),(x0+total,195)],teal,5)
    dash(b,x,195,x,392,gold)
    T(x,413,height,25,gold,True)
    if scene in ("marginal","conditional"):
        T((x+x0)/2,337,"1/2",28,blue,True)
        T((x+x0+total)/2,290,"1/3",26,teal,True)
