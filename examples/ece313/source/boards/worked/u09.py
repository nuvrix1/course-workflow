def draw(b, scene, t):
    from .graphics import (arrow, panel, progress, caption, axes, dash,
                           blue, teal, gold, ink, grey, pale, mint, peach)
    T, L, D = b.text, b.line, b.dot
    if scene == "route":
        panel(b,263,217,278,112,"Queue",pale,blue,35)
        panel(b,692,217,278,112,"Processor",mint,teal,35)
        arrow(b,404,217,548,217)
        T(263,317,"X ms",33,blue,True)
        T(692,317,"Y ms",33,teal,True)
        if t < 1:
            D(137+672*progress(t),254,9,gold)
        T(480,405,"Deadline   1.5 ms",31,ink,True)
        return

    def pdf(origin, scale, until, shade=False, cutoff=False):
        x,y = origin
        point = lambda s,h: (x+scale*s,y-scale*h)
        if shade:
            b.d.polygon([point(1.5,0),point(1.5,.5),point(2,0)],peach)
        if cutoff:
            dash(b,*point(1.5,0),*point(1.5,.82),gold,3)
            T(*point(1.5,.94),"1.5 ms",25,gold,True)
        axes(b,x,y,2*scale,scale,"s","",[(0,0),(scale,1),(2*scale,2)],[(scale,1)])
        end=min(until,1)
        if end>0:
            L([point(0,0),point(end,end)],teal,6)
        if until>1:
            L([point(1,1),point(until,2-until)],teal,6)
        dash(b,*point(1,0),*point(1,1),grey)
        T(x-12,y-scale-39,"Density",26,ink,True)

    if scene in ("area","answer"):
        pdf((243,406),231,2,scene=="answer" and t>.25,True)
        if scene=="answer" and t>.45:
            L([(591,290),(591,404)],gold,4)
            T(549,350,"0.5",24,gold,True)
            T(648,431,"0.5",24,gold,True)
        return

    x0, y0, unit = 104,395,210
    def pt(x,y):
        return (x0+unit*x, y0-unit*y)
    def line(x,y,a,z,color=ink,w=3):
        L([pt(x,y),pt(a,z)],color,w)
    axes(b,x0,y0,2*unit,unit,"x","y",[(0,0),(unit,1),(2*unit,2)],[(unit,1)])
    if scene!="region" or t>.3:
        b.d.polygon([pt(0,0),pt(0,1),pt(2,0)],pale)
        line(0,0,2,0)
        line(0,1,0,0)
    line(0,1,2,0,blue,5)
    if scene in ("region","triangle"):
        if scene=="region":
            caption(b,741,189,["Delay (ms)",("Queue    x",blue),"Processor    y"])
        else:
            caption(b,738,175,["Uniform point",("Base    2",blue),("Height    1",blue)])
        return
    if scene=="check":
        if t>.3:
            b.d.polygon([pt(1.5,0),pt(2,0),pt(1,.5)],peach)
            line(1,.5,2,0,blue,5)
            line(1,.5,1.5,0,gold,5)
            dash(b,*pt(1,0),*pt(1,.5),gold)
            dash(b,*pt(0,.5),*pt(1,.5),gold)
            T(x0-34,290,"0.5",24,gold,True)
            T(419,421,"1.5",24,gold,True)
        caption(b,737,191,["Original delays",("S > 1.5 ms",gold)])
        return
    s = {"sweep":.55, "band":.74,"substitute":1.5,"budget":1.5,"lower":1.5,"late":1.5}.get(scene)
    if scene=="wide":
        s=.55+.45*progress(t,0,.42)+.64*progress(t,.53,1)
    if scene=="rise":s=.1+.9*progress(t)
    if scene=="fall":s=1+progress(t)
    if s is None:raise ValueError(scene)
    a=max(0,2*s-2)
    top=s-a
    if scene=="band":
        width=.13*progress(t,.08,.55)
        b.d.polygon([pt(0,s),pt(0,s+width),pt(s+width,0),pt(s,0)],mint)
        line(0,s+width,s+width,0,teal,4)
        if t>.58:
            for x in (.18,.36,.54):
                line(x,s-x,x,s-x+width,gold,6)
    if scene in ("substitute","budget","lower","late"):
        dash(b,*pt(a,top),*pt(.17,s-.17),grey,3)
    line(a,top,s,0,teal,6)
    if scene in ("sweep","wide","late","rise","fall"):
        dash(b,*pt(a,top),*pt(a,0),teal)
        line(a,0,s,0,gold,7)
        for x in (a,s):
            D(*pt(x,0),6,gold)
    if scene in ("rise","fall"):
        pdf((621,378),139,s)
        D(621+s*139,378-139*(s-a),6,gold)
        return
    if scene=="late":
        T(419,421,"1.5",24,gold,True)
    if scene in ("substitute","budget","lower"):
        caption(b,737,182,["Delay limits",("x ≥ 0   and   y ≥ 0",ink),("x + 2y ≤ 2",blue)])
        return
    lines = {
        "sweep":["Total delay", "s = x + y"],
        "wide":["Slide the line", "Fixed total", "Width in x"],
        "band":["Nearby totals", "Same change in y", "Vertical thickness"],
        "late":["Total   1.5 ms", ("Feasible segment",teal), "Width in x"]
    }
    caption(b,737,182,lines[scene])
