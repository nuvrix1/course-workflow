def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption, axes,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L,D=b.text,b.line,b.dot
    def meter(x,y,sx,sy,shade=None):
        p=lambda u:(x+u*sx,y-max(0,abs(u)-.5)*sy)
        if shade:
            low,high=shade
            b.rect(x+low*sx,y-20,(high-low)*sx,36,peach)
        axes(b,x-sx,y,4*sx,2.5*sy,"x","y",[(0,"−1"),(sx,0),(2*sx,1),(3*sx,2),(4*sx,3)],[(.5*sy,"0.5"),(2.5*sy,"2.5")])
        L([p(-1),p(-.5),p(.5),p(3)],blue,6)
        if shade:L([(x+low*sx,y),(x+high*sx,y)],gold,7)
    if scene in ("meter","points","zero","atom","inverse","both","first","clip","second","direct"):
        x,y,sx,sy=260,397,115,94
        cutoff={"inverse":.25,"both":.5*progress(t),"first":.5,
                "clip":1,"second":1+1.5*progress(t),"direct":1}.get(scene,0)
        r=cutoff+.5
        shade=None if scene in ("meter","points","zero") else (1.5,3) if scene=="direct" else (max(-1,-r),r)
        meter(x,y,sx,sy,shade)
        if scene in ("meter","points"):
            u=-1+4*progress(t) if scene=="meter" else -1 if t<.34 else 2 if t<.66 else 0
            px=x+u*sx
            py=y-sy*max(0,abs(u)-.5)
            dash(b,px,py,px,y,grey)
            D(px,py,9,teal)
            lines=["Voltage (V)",("Input    %.1f"%u,blue),("Reading    %.1f"%max(0,abs(u)-.5),teal)]
        elif scene in ("atom","zero"):
            if scene=="atom":
                for z in (-.5,.5):D(x+sx*z,y,9,gold)
            lines=["Zero reading",("Which inputs?",blue)] if scene=="zero" else ["Input range",("−0.5 to 0.5",gold),("Length   1",ink)]
        else:
            py=y-cutoff*sy
            dash(b,x-sx if scene!="clip" else x-1.5*sx,py,x+3*sx,py,teal,3)
            D(x+r*sx,py,8,teal)
            dash(b,x+r*sx,py,x+r*sx,y,teal)
            if r<=1:D(x-r*sx,py,8,teal)
            if scene=="clip":
                dash(b,x-r*sx,py,x-r*sx,y,grey)
                T(x-1.5*sx,y-125,"?",31,gold,True)
            if scene=="direct":lines=["Above 1",("Input > 1.5",gold)]
            else:
                lines=["Cutoff   %.2g"%cutoff,("Two moving ends",teal) if scene in ("both","first") else
                       ("Lower limit?",ink) if scene=="clip" else
                       ("Left end fixed",gold) if scene=="second" else ("Input interval?",ink)]
        caption(b,784,185,lines,265)
        return
    if scene in ("cdf","check","slopes"):
        x,y,sx,sy=202,385,151,224
        def pt(u,v):return (x+u*sx,y-v*sy)
        axes(b,x,y,3*sx,sy,"y","CDF",[(0,0),(.5*sx,"0.5"),(2.5*sx,"2.5")],[(.25*sy,"¼"),(.5*sy,"½"),(sy,1)])
        L([pt(-.75,0),pt(0,0)],blue,5)
        D(*pt(0,0),9,blue)
        D(*pt(0,0),5,"white")
        if scene!="cdf":
            L([pt(0,.25),pt(.5,.5)],teal,6)
            L([pt(.5,.5),pt(2.5,1),pt(3,1)],blue,6)
            for z,v in [(.5,.5),(2.5,1)]:dash(b,*pt(z,0),*pt(z,v))
            if scene=="slopes":
                T(388,326,"Slope   1/2",25,teal,True)
                T(487,247,"Slope   1/4",25,blue,True)
        else:
            T(528,280,"Jump at zero",31,gold,True)
            arrow(b,407,287,219,327,gold)
        D(*pt(0,.25),8,gold)
        return
    if scene in ("missing","restore"):
        x,y,sx=168,388,172
        b.rect(x,y-196,sx*.5,196,mint)
        b.rect(x+sx*.5,y-98,sx*2,98,pale)
        L([(x,y-196),(x+.5*sx,y-196)],teal,5)
        L([(x+.5*sx,y-98),(x+2.5*sx,y-98)],blue,5)
        axes(b,x,y,2.7*sx,209,"y","Density",[(0,0),(.5*sx,"0.5"),(2.5*sx,"2.5")],[(98,"¼"),(196,"½")])
        T(211,292,"¼",34,teal,True)
        T(424,334,"½",34,blue,True)
        caption(b,779,203,["At zero",("Jump   1/4",gold)] if scene=="restore" else ["Total area",("3/4",gold)],198)
        return
    raise ValueError(scene)
