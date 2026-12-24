def draw(b,scene,t):
    from math import exp,factorial,sqrt
    from .graph_tools import bell
    from worked.graphics import (blue, teal, ink, gold, pale, grey, peach, mint, light,
                               progress, panel, dash, arrow)
    T,L,D=b.text,b.line,b.dot
    if scene in ("seats","clock","late"):
        b.d.rounded_rectangle((74,115,888,319),26,fill=light,outline=grey,width=3)
        for i in range(36):
            row,col=divmod(i,9)
            x=118+90*col
            y=147+41*row+(9 if row>=2 else 0)
            held=i<35 and scene=="late"
            if scene=="seats":held=i<int(36*progress(t))
            panel(b,x,y,72,36,str(i+1),mint if held else (peach if i==35 else "white"),
                  teal if held else (gold if i==35 else blue),20)
        T(270,382,"4 riders / min",28,blue,True)
        T(676,382,"12 minutes",28,ink,True)
        return
    if scene in ("sum","spread"):
        x=93
        L([(93,271),(867,271)],ink,3)
        for j,(w,label) in enumerate([(154,"1"),(92,"2"),(124,"3"),(232,"…"),(172,"36")]):
            D(x,271,7,ink)
            if j==3:dash(b,x+10,237,x+w-10,237,grey,4)
            else:
                b.rect(x+1,205,w-2,64,pale if j%2==0 else mint,blue if j%2==0 else teal)
                T(x+w/2,237,"W"+label.translate(str.maketrans("1236","₁₂₃₆")),26,ink,True)
            T(x+w,308,label,25)
            x+=w
        D(x,271,7,ink)
        T(93,308,0,25)
        arrow(b,93,148,867,148)
        T(480,113,"T",30,ink,True)
        T(480,390,"Rider number",25,grey)
        return
    if scene in ("time","continuous"):
        bell(b,446,355,98,232,lo=2,shade=peach)
        for z in (-2,-1,0,1,2):
            x=446+98*z
            L([(x,355),(x,366)],ink)
            T(x,391,f"{9+1.5*z:g}",25,ink if z!=2 else gold,True)
        dash(b,642,200,642,355,gold,4)
        T(650,167,"12 min",26,gold,True)
        T(839,390,"Time",24)
        return
    if scene=="count":
        panel(b,259,187,322,90,"Count by 12 min")
        arrow(b,425,187,527,187,ink,4)
        panel(b,691,187,309,90,"Mean = variance",mint,teal)
        T(480,344,"At least one empty seat",31,gold,True)
        return
    if scene=="cells":
        # Magnify the boundary. The vertical scale is proportional to mass.
        for k in range(31,40):
            x=475+84*(k-35)
            y=369-235*exp(-48)*48**k/factorial(k)/(exp(-48)*48**39/factorial(39))
            chosen=k<=35 and progress(t,0,.6)>=(k-30)/5
            b.rect(x-42,y,84,369-y,peach if chosen else pale,gold if chosen else blue)
            T(x,397,k,24,gold if chosen else ink,True)
        if t>.65:
            dash(b,517,126,517,369,gold,3)
            T(517,98,"35.5",26,gold,True,on="!thirty five and a half")
        L([(63,369),(875,369)],ink,3)
        return
    if scene in ("normal","second","exact","recursive","value"):
        x0=489
        sd=106
        dx=sd/sqrt(48)
        use_counts=scene in ("exact","recursive","value")
        if use_counts:
            prob=lambda k:exp(-48)*48**k/factorial(k)
            for k in range(23,74):
                x=x0+dx*(k-48)
                h=232*prob(k)/prob(48)
                b.rect(x-dx/2,361-h,dx,h,peach if k<=35 else pale,gold if k<=35 else blue)
            arrow(b,91,361,900,361)
        else:bell(b,x0,361,sd,230,hi=-12.5/sqrt(48),shade=peach)
        cut=x0-12.5*dx
        dash(b,cut,188,cut,361,gold,4)
        T(cut,152,"k ≤ 35" if use_counts else "35.5",27,gold,True)
        T(x0,396,"48",25,blue,True)
        T(815,396,"Riders",24)
        if use_counts:T(140,410,"Detail near 35",21,grey)
        return
    if scene=="compare":
        arrow(b,257,391,881,391)
        X=lambda p:262+597*(p-.02)/.02
        for j in range(5):
            p=.02+j*.005
            x=X(p)
            L([(x,385),(x,398)],ink)
            T(x,421,f"{p:.3f}",23)
        for j,(label,p,color) in enumerate([("Time",.0228,blue),("Exact",.0309,teal),("Count",.0356,gold)]):
            y=167+82*j
            T(137,y,label,31,color,True)
            L([(262,y),(859,y)],light,6)
            D(X(p),y,10,color)
            T(X(p),y-34,f"{p:g}",24,color,True)
        return
    raise ValueError(scene)
