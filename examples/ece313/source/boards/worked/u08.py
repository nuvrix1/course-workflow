def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption, axes,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L,D=b.text,b.line,b.dot
    if scene=="sensor":
        T(480,135,"Signed displacement (mm)",31,ink,True)
        for i in range(-4,5):
            x=480+88*i
            L([(x,301),(x,342 if i%2 else 357)],ink,3)
            if i%2==0:T(x,388,("%g"%(i/4)).replace("-","−"),25,ink,True)
        L([(121,301),(839,301)])
        x=480+265*(progress(t,0,.3)-2*progress(t,.3,.7)+progress(t,.7,1))
        panel(b,x,215,122,66,"Sensor",pale,blue,27)
        arrow(b,x,249,x,295,blue,4)
        return
    def plot(x,half,k,mode,weighted=False,labels=True):
        y,h=383,208
        p=lambda u,v:(x+half*u,y-h*v)
        w0,w1=(2/3,1/3) if weighted else (1,1)
        if mode=="fa":
            for s in (-1,1):
                b.d.polygon([p(s*k,0),p(s*k,1-k),p(s,0)],peach)
        if mode=="miss":
            b.rect(*p(-k,.5),2*k*half,h*.5,peach)
        L([p(-1.08,0),p(1.08,0)])
        for u in (-1,0,1):
            L([p(u,.025),p(u,-.025)])
            T(x+half*u,y+29,str(u).replace("-","−"),23,ink)
        if mode!="miss":L([p(-1,0),p(0,w0),p(1,0)],blue,6)
        if mode!="fa":
            L([p(-1,.5*w1),p(1,.5*w1)],teal,5)
            for u in (-1,1):
                L([p(u,0),p(u,.5*w1)],teal,3)
        if mode in ("fa","miss","region"):
            for s in (-1,1):
                dash(b,*p(s*k,0),*p(s*k,.94),grey,2)
                if labels:T(x+s*k*half,157,("−" if s<0 else "")+str(k),24,gold,True,
                            on="!three quarters" if scene=="new" else None)
                if mode=="region":L([p(s*k,0),p(s,0)],gold,8)
        if mode=="both" and scene=="central":
            for s in (-1,1):
                D(*p(s*.5,.5),8,gold)
    if scene in ("recount","average","summary"):
        k=.5 if scene=="average" else .75
        for x,mode,txt in [(255,"fa","Tight · false alarm"),(701,"miss","Loose · miss")]:
            plot(x,169,k,mode,labels=False)
            T(x,123,txt,28,ink,True)
        return
    if scene=="compare":
        for i,s in enumerate(["Rule","False alarm","Miss"]):
            T([202,480,758][i],128,s,28,ink,True)
        T(480,175,"Weight  2/3",23,blue,True)
        T(758,175,"Weight  1/3",23,teal,True)
        for i,row in enumerate((("Old","1/4","1/2"),("New","1/16","3/4"))):
            for j,value in enumerate(row):
                panel(b,[202,480,758][j],255+110*i,187,83,value,
                      mint if j==2 else pale,teal if j==2 else blue,30)
        return
    mode={"curves":"both","predict":"both","central":"both","regions":"region",
          "false":"region","triangles":"fa","miss":"miss","prior":"region",
          "weight":"both","new":"region"}[scene]
    k=.75 if scene=="new" else .5
    weighted=scene in ("weight","new")
    plot(315,222,k,mode,weighted)
    caption(b,736,179,{
      "curves":["Densities",("Tight    1 − |x|",blue),("Loose    1/2",teal)],
      "predict":["Equal priors",("Tight",blue),("Loose",teal)],
      "central":["Equal heights",("Tight",blue),("Loose",teal)],
      "regions":["Inspect",("Both outer intervals",gold)],
      "false":["False alarm",("Tight mounting",blue),("Inspect",gold)],
      "triangles":["Tight mounting",("Two triangles",gold)],
      "miss":["Loose mounting",("Central interval",gold)],
      "prior":["New mix",("Tight   2/3",blue),("Loose   1/3",teal)],
      "weight":["Weighted heights",("Tight   × 2/3",blue),("Loose   × 1/3",teal)],
      "new":["New boundaries",("Tight   × 2/3",blue),("Loose   × 1/3",teal)]}[scene],316)
