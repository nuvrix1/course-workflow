def draw(b, scene, t):
    from . import graph_tools as graph
    from worked.graphics import blue, teal, ink, gold, pale, grey, peach, mint, light, progress, panel, dash, arrow
    T,L,D=b.text,b.line,b.dot
    if scene in ("ticket","promise"):
        # The promise and the supervisor share one time line.
        panel(b,202,154,206,66,"Check in")
        panel(b,732,154,320,66,"Supervisor arrives",mint,teal)
        L([(202,196),(202,338)],blue,3)
        L([(732,196),(732,338)],teal,3)
        arrow(b,128,295,870,295)
        T(202,365,"0",32,blue,True)
        T(732,365,"5 min",32,teal,True)
        for i in range(1,5):
            L([(202+106*i,287),(202+106*i,303)],grey,3)
            T(202+106*i,325,i,23)
        if scene=="ticket":
            for j,stop in enumerate((.22,.36,.68,.87,1)):
                x=202+530*min(stop,progress(t,.03*j,.85+.035*j))
                b.rect(x-11,208+15*j,22,12,blue if stop<1 else gold)
        else:
            panel(b,460,233,400,66,"Credit if  T ≥ 5 min",peach,gold)
            D(732,295,10,gold)
        return
    if scene=="split":
        # Heights of the three bands of accumulated mass.
        for i,(a,z,label,color,value) in enumerate([(0,.4,"T ≤ 2",blue,"0.4"),(.4,.7,"2 < T < 5",teal,"0.3"),(.7,1,"T = 5",gold,"0.3")]):
            x=80+800*a
            w=800*(z-a)
            T(x+w/2,183,label,31,color,True)
            b.rect(x,225,w,92,light,"white")
            wt=w*progress(t,i/3,(i+1)/3)
            if wt>0:
                b.rect(x,225,wt,92,color,"white")

        T(80,350,0,26)
        T(880,350,1,26)
        return
    x0,x5,y0,y1=178,668,387,115
    def y(f):return y0-(y0-y1)*f
    def x(v):return x0+(x5-x0)*v/5
    # Never connect the open and closed dots by a solid vertical line.
    arrow(b,61,y0,874,y0)
    arrow(b,x0,y0+9,x0,81)
    T(881,y0+31,"min",23)
    T(94,97,"F(t)",28,ink,True)
    for v in (0,2,5):
        L([(x(v),y0),(x(v),y0+7)],ink)
        T(x(v),y0+26,v,25,ink,True)
    interior=scene in ("two","inside","limit")
    for v in (.2,.7,1,*([.4] if interior else [])):
        if v!=.2:
            dash(b,x0,y(v),x(2 if v==.4 else 5),y(v),grey,2)
        T(x0-40,y(v),f"{v:g}",23,on="!four tenths" if v==.4 and scene=="two" else None)
    if scene in ("line","rise","two","inside","limit"):
        dash(b,x(2),y0,x(2),y(.4),gold,3)
    dash(b,x5,y0,x5,y(.7),grey,2)
    L([(52,y0),(x0,y0)],blue,6)
    L([(x0,y(.2)),(x5,y(.7))],blue,6)
    L([(x5,y1),(862,y1)],blue,6)
    if scene in ("rise","two","inside"):
        a,z=(0,5) if scene=="rise" else ((0,2) if scene=="two" else (2,5))
        z=a+(z-a)*progress(t)
        if z>a:
            L([(x(a),y(.2+a/10)),(x(z),y(.2+z/10))],teal,9)
        if scene=="rise":
            dash(b,x0,y(.2),x5,y(.2),gold,3)
            dash(b,x5,y(.2),x5,y(.7),gold,3)
            T(759,264,"rise",26,gold,True)
    moved = scene=="invalid" and t < .95
    for xx,yy,filled in [(x0,y0,False),(x0,y(.2),True),(x5,y(.7),moved),(x5,y1,not moved)]:
        D(xx,yy,10,blue)
        if not filled:D(xx,yy,5,"white")
    if scene in ("zero","credit","edit","difference","limit"):
        xx=x0 if scene=="zero" else x5
        lo,hi=(0,.2) if scene=="zero" else (.7,1)
        if scene=="edit":
            graph.ring(b,x5,y1,gold)
        else:
            xx=xx+33 if scene!="zero" else xx+32
            if t>0:arrow(b,xx,y(lo),xx,y(lo+(hi-lo)*progress(t)),gold,4)
            if scene=="limit":graph.ring(b,x(2),y(.4),teal)
    if scene in ("before","invalid"):
        xx=5-4*progress(1-t) if scene=="before" else 5+1.85*progress(1-t)
        yy=y(.2+xx/10) if scene=="before" else y1
        graph.ring(b,x(xx),yy,gold)
        if moved: T(779,196,"F(5) = 0.7 ?",24,gold,True)
    if scene in ("two","inside"):
        D(x(2),y(.4),9,teal)
