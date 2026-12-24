def draw(b,scene,t):
    from math import exp
    from worked.graphics import (arrow, dash, panel, caption, axes, bar, progress, blue,
                                 pale, teal, mint, gold, peach, grey, light, ink)
    T,L,D=b.text,b.line,b.dot
    if scene in ("passes","nothing","roles","tasks","compare","confidence","rule","trade"):
        if scene in ("passes","nothing","compare","rule"):
            for i in range(25):
                if scene=="passes" and i>25*t:continue
                x,y=163+61*(i%5),141+63*(i//5)
                panel(b,x,y,54,54,"✓",mint,teal,31)
            caption(b,682,183,{"passes":["25 tests",("All passed",teal)],
                 "nothing":["Failure rate   10%",("No failures?",ink)],
                 "compare":["Estimate",("Test a claim",blue)],
                 "rule":["Accept if all pass",("Failure rate ≥ 10%",gold),("Accept ≤ 5%",ink)]}[scene],361)
            return
        if scene=="roles":
            for j in range(2):
                y=181+158*j
                panel(b,256,y,264,103,"Failure rate",pale,blue)
                panel(b,710,y,264,103,"Count",mint,teal)
                start,end=(395,572) if not j else (572,395)
                arrow(b,start,y,end,y,ink,4)
                T(480,y-47,"Predict" if not j else "Estimate",25)
        else:
            rows={"tasks":[("Estimate","Which rate?"),("Decide","Which model?")],
                  "trade":[("More tests","One failure rejects"),("Good design","More chances to fail")],
                  "confidence":[("Known rate","Chance of acceptance"),("Clean record","Unknown rate")]}[scene]
            for j,(left,right) in enumerate(rows):
                y=183+j*151
                panel(b,244,y,326,89,left,pale,blue,28)
                if scene=="confidence" and j:
                    T(461,y,"?",33,gold,True)
                else:arrow(b,412,y,516,y)
                T(720,y,right,28,ink,True,396)
        return
    if scene in ("runs","rates","models","product","empty","reverse"):
        empty=scene in ("empty","reverse")
        if empty:
            T(315,147,"Observed",29,ink,True)
            T(714,147,"Next 2 hours",29,ink,True)
            for j in range(6):
                x=91+129*j
                b.rect(x,223,129,85,(pale if j==0 else mint) if j<4 else "white",
                       (blue if j==0 else teal) if j<4 else gold)
                if j==0:
                    for k in range(3):D(x+33+32*k,265,10,blue)
                T(x,337,j,24,ink)
            T(865,337,"6 h",24,ink)
            T(155,393,"3 events",25,blue,True)
            T(414,393,"0 events",25,teal,True)
            T(738,393,"0 events?",25,gold,True)
            return
        T(480,142,"Observed windows",30,ink,True)
        for j in range(4):
            x=130+175*j
            b.rect(x,246,175,95,pale if j==0 else mint,blue if j==0 else teal)
            if j==0:
                for k in range(3):
                    if scene!="runs" or t>k*.13:D(x+43+44*k,293,11,blue)
            T(x,375,j,26,ink)
        T(830,375,"4 h",26,ink)
        average=scene in ("models","product")
        T(217,201,"Mean λ" if average else "3 events",27,blue,True)
        T(565,201,"Mean 3λ" if average else "0 events",27,teal,True)
        return
    if scene in ("slope","allzero","endpoint","domain","best","ten","worst"):
        pcase=scene in ("best","ten")
        varying=scene=="slope"
        worst=scene=="worst"
        x,y=139,392
        w,h=414,221
        top=2 if varying else 1
        pts=[]
        for j in range(251):
            z=top*j/250
            if varying:f=(z/.75)**3*exp(3-4*z)
            elif pcase or worst:f=(1-z)**25
            else:f=exp(-4*z)
            pts.append((x+w*j/250,y-h*f))
        xt=[(0,0),(w,top)]
        axes(b,x,y,w,h,"p" if pcase or worst else "λ","",xt,[] if varying else [(h,1)])
        T(x+140,122,"Probability of all passes" if pcase or worst else "Relative likelihood",26,ink,True)
        if scene!="allzero":L(pts,blue,5)
        if varying:
            dash(b,x+w*.375,y,x+w*.375,y-h,gold,3)
            D(x+w*.375,y-h,9,gold)
        elif scene in ("best","domain","endpoint"):
            D(x,y-h,9,gold)
            if scene=="domain":D(x,y-h,5,"white")
        elif scene in ("ten","worst"):
            xx=x+w*.1
            D(xx,y-h*.9**25,9,gold)
            dash(b,xx,y-30,xx,y-142,gold,3)
            T(xx+36,y-167,"0.1",25,gold,True)
        if scene=="allzero":arrow(b,486,280,216,280,teal,5)
        caption(b,756,184,{"slope":["Peak",("3 events",blue),("4 hours",teal)],
           "endpoint":["Zero allowed",("4 quiet hours",gold)],"domain":["Positive rates",("No maximum",gold)],
           "allzero":["4 quiet hours",("Smaller rate",teal)],
           "best":["25 tests",("Zero failures",teal)],
           "ten":["Failure rate",("p = 0.1",gold)],
           "worst":["Failure rate",("p ≥ 0.1",gold)]}[scene],257)
        return
    if scene not in ("logs","test"):raise ValueError(scene)
    T(480,127,"Acceptance at p = 0.1",30,ink,True)
    for j in range(6):
        n=25+j
        x=166+j*125
        height=2850*.9**n
        bar(b,x,381,77,height,blue if scene=="logs" or n<=28 else teal)
        T(x,414,n,26,ink,True)
        if scene=="test":T(x,333,f"{.9**n:.2%}",20,"white",True,70)
    L([(95,381),(868,381)])
    if scene=="test":
        dash(b,95,238.5,867,238.5,gold,4)
        T(72,237,"5%",23,gold,True)
