def draw(b,scene,t):
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("servers","source","look","rule","mixture","odds","answer"):
        if scene in ("servers","source"):
            for i in range(2):
                y=182+151*i
                panel(b,210,y,244,90,"Message "+("X","Y")[i],(pale,mint)[i],(blue,teal)[i])
                if scene=="servers":
                    b.rect(427,y-33,357,66,(pale,mint)[i],(blue,teal)[i])
                    T(427,y+57,0,24,ink,True)
                    T(784,y+57,"1 s",24,ink,True)
                    T(607,y,"Uniform",27,ink)
                else:
                    arrow(b,343,y,550,260,(blue,teal)[i],4)
            if scene=="source":panel(b,706,260,296,121,"Shared clock?",peach,gold)
        elif scene in ("mixture","odds","answer"):
            a,bg=("Independent","Shared clock") if scene=="mixture" else ("Normal","Fault")
            for i,txt in enumerate((a,bg)):
                y=179+153*i
                panel(b,232,y,298,98,txt,(pale,mint)[i],(blue,teal)[i])
                T(519,y,("1/2" if scene=="mixture" else ("2/3","1/3")[i]),31,ink,True)
                T(748,y,("0.04","0.20" if scene=="mixture" else "0.12")[i],31,(blue,teal)[i],True)
            T(518,108,"Weight",24,ink)
            T(748,108,"P(flash)",24,ink)
        else:
            rows=[("Observation","Decision"),("Two densities","Possible values")] if scene=="rule" else [("Both deadlines","Joint CDF"),("Count pair","Joint PMF")]
            for i,(a,z) in enumerate(rows):
                y=174+156*i
                panel(b,242,y,343,86,a,pale,blue)
                panel(b,710,y,343,86,z,mint,teal)
                arrow(b,423,y,531,y)
        return
    if scene in ("ranges","outside","only","shared","prior","decision","errors","neither"):
        x,y=116,391
        width=90
        X=lambda z:x+width*z
        h0,h1=(136,204) if scene!="prior" else (192,72)
        if scene=="prior":
            T(349,122,"Prior × density",27,ink,True)
        for start,stop,height,col in [(1,4,h0,blue),(0,2,h1,teal)]:
            L([(X(start),y),(X(start),y-height),(X(stop),y-height),(X(stop),y)],col,5)
            for j in (start,stop):D(X(j),y-height,7,col)
        ticks=[1,2,3,4] if scene!="neither" else [1,2,3,4,5]
        axes(b,x,y,width*5.15,233,"x","",[(v*width,v) for v in [0]+ticks],
             [] if scene=="prior" else [(h0,"1/3"),(h1,"1/2")])
        if scene in ("outside","only","neither"):
            v=5 if scene=="neither" else .5
            dash(b,X(v),y-5,X(v),161,gold,3)
            T(X(v),134,"5" if v==5 else "0.5",23,gold,True)
            if scene=="only":D(X(.5),y-h1,10,gold)
        if scene in ("shared","prior","decision","errors"):
            L([(X(1),y-12),(X(2),y-12)],gold,7)
        caption(b,768,165,{"ranges":["Machine",("0    [1, 4]",blue),("1    [0, 2]",teal)],
            "outside":["Weight 0.5",("Zero density",blue)],
            "only":["Only machine 1",("Density 1/2",teal)],
            "shared":["Overlap",("1/2   vs   1/3",teal)],
            "prior":["Prior",("0    4/5",blue),("1    1/5",teal)],
            "decision":["Choose",("1   below 1",teal),("0   from 1 to 4",blue)],
            "errors":["Prior weights",("Machine 0   4/5",blue),("Machine 1   1/5",teal)],
            "neither":["Weight 5",("Neither model",gold)]}[scene],278)
        return
    if scene not in ("unit","bad","edge","clip","last","max","min","depend","both","same","plane","joint","finish"):
        raise ValueError(scene)
    x,y,s=150,399,253
    X=lambda a:x+s*a
    Y=lambda a:y-s*a
    b.rect(x,y-s,s,s,light,grey)
    beyond=scene in ("bad","edge")
    joint=scene in ("both","same","plane","joint","finish")
    if beyond:
        u,v=(2 if scene=="bad" else 2-progress(t)),.75
    elif scene in ("both","same"):
        u=v=.2
    elif scene in ("joint","finish","unit"):
        u,v=.68,.43 if scene!="finish" else 1
    else:
        u=v=.5
    if scene=="min":
        b.rect(x,Y(1),s*u,s,pale,blue)
        b.rect(x,Y(v),s,s*v,pale,blue)
    if scene not in ("clip","last","plane"):
        b.rect(x,Y(v),min(s,u*s),v*s,mint,teal)
        if beyond:dash(b,X(u),y,X(u),Y(v),gold,3)
        if scene=="bad":dash(b,X(1),Y(v),X(u),Y(v),gold,3)
    if scene in ("same","plane","joint","finish"):
        L([(x,y),(X(1),Y(1))],blue,4)
        if scene!="plane":L([(x,y),(X(min(u,v)),Y(min(u,v)))],gold,7)
    axes(b,x,y,s*(2.03 if beyond else 1),s,"X","Y",[(s,1)]+([(2*s,2)] if beyond else []),[(s,1)])
    if scene not in ("clip","last","plane"):
        if not beyond:T(X(u),y+25,"u" if scene in ("joint","finish","unit") else "0.2" if joint else "c",24,teal,True)
        if v<1:T(x-28,Y(v),"3/4" if beyond else "v" if scene in ("joint","unit") else "0.2" if joint else "c",23,teal,True)
    caption(b,794 if beyond else 683,169,{
        "unit":["Meet both",("Width u",teal),("Height v",teal)],
        "bad":["Deadlines",("2 and 3/4",gold)],
        "edge":["First limit",("2 to 1",gold)],
        "clip":["Outside the square",("Each delay ≤ 1",teal)],
        "last":["Both delays ≤ c",("Which region?",teal)],
        "max":["Last by c",("Both qualify",teal)],
        "min":["First by c",("Either qualifies",blue),("Overlap",teal)],
        "depend":["Both by c",("Use F(c, c)",teal)],
        "both":["Flash",("Both delays ≤ 0.2",teal)],
        "same":["Shared clock",("X = Y",blue),("First fifth",gold)],
        "plane":["Line X = Y",("Area 0",grey),("Positive probability",blue)],
        "joint":["Two contributions",("Product",teal),("Earlier deadline",gold)],
        "finish":["Meet Y deadline",("Always",teal)]}[scene],221 if beyond else 381)
