def draw(b,scene,t):
    from math import comb, exp, sqrt, pi
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("wait","allowed","twoends"):
        # First vary the permissible waits along a *time* axis. In the
        # next picture the horizontal axis is the *parameter* b itself.
        X=lambda s:214+78*s
        for i,limit in enumerate((3,4,8)):
            y=193+i*80
            T(124,y,f"b = {limit} s",28,ink,True)
            col=blue if scene=="wait" else grey if i==0 else teal
            L([(X(0),y),(X(limit),y)],col,8)
            for x in (0,limit):D(X(x),y,10,col)
        axes(b,X(0),405,633,0,"s","",[(X(s)-X(0),s) for s in (0,2,3,4,6,8)])
        for value in ((2,4) if scene=="twoends" else (4,)):
            dash(b,X(value),146,X(value),401,gold,3,9)
            T(X(value),119,f"Wait   {value} s",26,gold,True)
        return
    if scene in ("highest","excluded"):
        x,y,w,h=143,396,411,211
        X=lambda s:x+w*s/10
        Y=lambda s:y-h*4/s
        axes(b,x,y,w,h+23,"b","",[(0,0),(w*.4,4),(w*.8,8)],[(h,"1/4"),(h*.5,"1/8")])
        L([(x,y),(X(4),y)],blue,5)
        L([(X(j/20),Y(j/20)) for j in range(80,201)],blue,5)
        for v in (y,Y(4)):
            D(X(4),v,10,blue)
            if (v==y)==(scene=="highest"):D(X(4),v,6,"white")
        T(328,116,"Likelihood",28,ink,True)
        caption(b,748,188,["Reading   4 s",("Endpoint",ink),
                 ("included",teal) if scene=="highest" else ("excluded",gold)],273)
        return
    if scene=="rates":
        x,y,w,h=134,393,513,222
        X=lambda s:x+w*s/8
        Y=lambda d:y-h*d/.85
        v=.75-.65*progress(t)
        axes(b,x,y,w,h,"s","",[(X(i)-x,i) for i in range(0,9,2)])
        T(362,120,"Exponential density",28,ink,True)
        L([(X(j/50),Y(v*exp(-v*j/50))) for j in range(401)],blue,5)
        dash(b,X(4),173,X(4),y,gold,3)
        D(X(4),Y(v*exp(-4*v)),9,gold)
        T(X(4)+74,177,"Wait   4 s",26,gold,True)
        caption(b,808,204,["Rate",(f"{v:.2f} / s",blue)],194)
        return
    if scene in ("ratefit","tworates"):
        double=scene=="tworates"
        mode=1/3 if double else .25
        f=(lambda l:l*l*exp(-6*l)) if double else (lambda l:l*exp(-4*l))
        x,y,w,h=128,395,495,207
        X=lambda value:x+value*w
        Y=lambda value:y-h*f(value)/f(mode)
        T(377,118,"Likelihood",28,ink,True)
        axes(b,x,y,w,h+17,"λ","",[(0,0),(w*.5,"0.5"),(w,1)])
        L([(X(j/320),Y(j/320)) for j in range(321)],blue,5)
        D(X(0),Y(0),8,blue);D(X(0),Y(0),5,"white")
        dash(b,X(mode),Y(mode),X(mode),y,gold,3)
        D(X(mode),Y(mode),10,gold)
        caption(b,791,167,["Waits" if double else "Wait",
                 ("4 s and 2 s" if double else "4 s",blue),("λ per second",ink)],244)
        return
    if scene=="twowaits":
        T(478,121,"Independent waits",28,ink,True)
        for i,s in enumerate((4,2)):
            x,y=116,210+82*i
            L([(x,y),(x+s*81,y)],(blue,teal)[i],7)
            D(x+s*81,y,10,(blue,teal)[i])
        axes(b,116,357,420,0,"s","",[(81*i,i) for i in range(6)])
        caption(b,746,172,["Estimate",("Uniform limit",blue),("Exponential rate",teal)],325)
        return
    if scene in ("gap","above","flat","lower","bridge","none","higher","verify","inverse","left"):
        x,y,w,h=150,391,471,224
        X=lambda z:x+w*(z+2.5)/7
        Y=lambda v:y-v*h
        if scene in ("gap","above"):
            T(314,119,"Input density",27,ink,True)
            for a,z in [(-2,-1),(1,4)]:
                b.rect(X(a),y-155,X(z)-X(a),155,pale,blue)
            if scene=="above":
                b.rect(X(2),y-155,X(4)-X(2),155,teal)
                T(X(3),y-69,"1/2",28,"white",True)
            vals=[-2,-1,1,2,4] if scene=="above" else [-2,-1,1,4]
            axes(b,x,y,w,h,"x","",[(X(v)-x,v) for v in vals],[(155,"1/4")])
            caption(b,801,177,["High scores",("X > 2",teal)] if scene=="above" else ["Two intervals",("Gap",grey),("−1 to 1",grey)],203)
            return
        T(298,119,"Cumulative score",27,ink,True)
        levels=[-2,-1,1,4]
        axes(b,x,y,w,h,"x","",[(X(i)-x,i) for i in levels],[(h*.25,"1/4"),(h,1)])
        shape=[(-2.5,0),(-2,0),(-1,.25),(1,.25),(4,1),(4.5,1)]
        L([(X(u),Y(v)) for u,v in shape],blue,5)
        if scene in ("bridge","none","left","inverse"):
            L([(X(-1),Y(.25)),(X(1),Y(.25))],gold,6)
            dash(b,x,Y(.25),X(-1),Y(.25),gold,3)
            for u in [-1,1]:D(X(u),Y(.25),8,gold)
            if scene=="left":D(X(-1),Y(.25),13,teal)
        if scene in ("lower","higher","verify"):
            v=.125 if scene=="lower" else .75 if scene=="higher" else .05+.65*progress(t)
            u=4*v-(2 if v<=.25 else 0)
            dash(b,x,Y(v),X(u),Y(v),teal,3)
            dash(b,X(u),Y(v),X(u),y,teal,3)
            D(X(u),Y(v),10,teal)
        caption(b,789,169,{"flat":["Score",("U = F(X)",blue)],
            "lower":["First interval",("U = 1/8",teal)],
            "bridge":["U = 1/4",("Point mass?",gold)],
            "none":["Flat part",("−1 to 1",gold)],
            "higher":["X = 3",("U = 3/4",teal)],
            "verify":["Cutoff u",("Input x",teal)],
            "inverse":["Start at U",("Find x",gold)],
            "left":["U = 1/4",("First match",teal)]}[scene],235)
        return
    if scene in ("rank","counts","maps","atoms","discrete"):
        if scene=="rank":
            T(480,135,"Input",28,blue,True)
            for a,z in [(-2,-1),(1,4)]:
                b.rect(480+105*(a-1),179,(z-a)*105,51,pale,blue)
            arrow(b,473,240,473,303)
            b.rect(165,312,630,53,mint,teal)
            T(166,404,0,25,teal,True)
            T(795,404,1,25,teal,True)
            T(480,405,"Uniform score?",27,ink,True)
        elif scene in ("atoms","discrete"):
            for i in range(3):
                y=167+i*99
                panel(b,244,y,214,74,["−1","2","3"][i],pale,blue)
                arrow(b,364,y,596,y)
                panel(b,716,y,214,74,"?" if scene=="atoms" else "One score",mint,teal)
            T(244,424,"Rounded input",23,ink)
            T(716,424,"Mapped output",23,ink)
        else:
            rows=[("Count","Smooth estimate"),("Reading","Model parameter")] if scene=="counts" else [("Input set","Output set"),("Input probability","Output probability")]
            for i,(a,z) in enumerate(rows):
                y=181+146*i
                panel(b,238,y,347,95,a,pale,blue,28)
                panel(b,719,y,347,95,z,mint,teal,28)
                if scene=="maps" and not i:arrow(b,536,y,422,y)
                else:arrow(b,422,y,536,y)
        return
    if scene in ("batch","count"):
        for j in range(64):
            x,y=133+40*(j%8),125+40*(j//8)
            hit=(j*7)%64 < 40
            if scene=="batch" and j>t*67:continue
            D(x,y,14,teal if hit else light)
        caption(b,670,158,["64 readings",("40 scores > 1/2",teal),("Flag",gold)] if scene=="batch" else
            ["Count of high scores",("64 trials",teal),("p = 1/2",blue)],387)
        return
    if scene in ("propose","cell","edge"):
        lab=scene=="edge"
        k=40 if lab else 58
        n=64 if lab else 100
        T(480,136,"Flag at 40 or more" if lab else "57 green covers in stock",28,ink,True)
        for i in range(-3,3):
            x=545+i*116
            c=teal if i>=0 and scene!="propose" else blue
            height=213*comb(n,k+i)/comb(n,k-3)
            bar(b,x,383,116,height,mint if c==teal else pale,c)
            T(x,415,k+i,24,c,True)
        if scene=="cell":
            for z in [487,603]:
                dash(b,z,192,z,385,gold,3)
                T(z,175,"57.5" if z==487 else "58.5",23,gold,True)
        return
    if scene in ("scale","number","exact","tail","compare","zero","rare","why"):
        lab=scene in ("tail","compare")
        rare=scene in ("zero","rare","why")
        n,p,k=(64,.5,40) if lab else (100,.01,1) if rare else (100,.5,58)
        mu=n*p
        sigma=sqrt(mu*(1-p))
        x,y,w,h=97,382,488,225
        a,z=(-2,5) if rare else (mu-3.4*sigma,mu+3.4*sigma)
        X=lambda v:x+w*(v-a)/(z-a)
        height=h*sigma*(2*pi)**.5
        for j in range(max(0,int(a)+1),int(z)+1):
            pm=comb(n,j)*p**j*(1-p)**(n-j)
            pick=j>=k if not rare else j==0
            bar(b,X(j),y,X(1)-X(0),pm*height,mint if pick else pale,teal if pick else blue)
        if scene!="rare":
            L([(X(v),y-h*exp(-.5*((v-mu)/sigma)**2)) for v in [a+i*(z-a)/500 for i in range(501)]],ink,4)
            dash(b,X(k-.5),y,X(k-.5),127,gold,4)
            T(X(k-.5),105,str(k-.5),24,gold,True)
        labels=([0,1,2,3,4] if rare else [mu-sigma*2,mu,k])
        axes(b,x,y,w,h,"","",[(X(v)-x,int(v)) for v in labels])
        caption(b,767,166,{"scale":["100 customers",("p = 1/2",blue),("58 or more",teal)],
            "number":["58 or more",("Normal tail",teal)],
            "exact":["Exact binomial",("Normal at 57.5",teal),("Normal at 58",gold)],
            "rare":["100 customers",("p = 0.01",blue),("None?",teal)],
            "zero":["Zero green",("Binomial bar",teal),("Normal to 0.5",gold)],
            "why":["Mean   1",("Skewed count",blue)],
            "tail":["40 or more",("Normal tail",teal)],
            "compare":["Exact binomial",("Normal   3.04%",teal)]}[scene],289)
        return
    raise ValueError(scene)
