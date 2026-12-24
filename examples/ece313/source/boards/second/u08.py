def draw(b,scene,t):
    from worked.graphics import blue, teal, ink, gold, pale, grey, peach, mint, light, progress, panel, dash, arrow
    T,L,D=b.text,b.line,b.dot
    if scene=="jobs":
        for i,name in enumerate(["X","Y"]):
            y=177+i*170
            T(95,y,"Job "+name,25,blue,True)
            L([(190,y),(778,y)],blue,6)
            for x,label in [(190,0),(484,"1/2"),(778,"1 s")]:
                L([(x,y-10),(x,y+10)],blue,3)
                T(x,y+39,label,25,ink,True)
        dash(b,484,103,484,165,gold,4)
        dash(b,484,236,484,253,gold,4)
        dash(b,484,304,484,335,gold,4)
        T(484,276,"Deadline",26,gold,True)
        return
    if scene=="coin":
        for i,label in enumerate(["Shared","Separate"]):
            x=242+i*476
            T(x,118,["Heads","Tails"][i],28,ink,True)
            T(x,410,label,27,ink,True)
            if not i:panel(b,x,198,168,70,"Timer",mint,teal)
            for j,name in enumerate(["X","Y"]):
                a=x+91*(2*j-1)
                if i:panel(b,a,198,153,70,"Timer",pale,blue)
                arrow(b,a if i else x,239,a,303,blue if i else teal,4)
                T(a,341,name,32,blue if i else teal,True)
        return
    def plane(x,y,w,kind,boundary,labels,focus):
        def point(u,v):
            return (x+u*w,y-v*w)
        def block(u,v,a,c,fill):
            b.rect(*point(u,c),(a-u)*w,(c-v)*w,fill)
        block(0,0,1,1,light if kind=="line" else pale)
        if boundary:
            u,v=boundary
            if focus=="gap":
                block(0,v,u,1,mint)
            elif focus=="reverse":
                block(0,v,u,1,mint)
                block(u,0,1,v,mint)
            elif focus=="either":
                block(0,0,1,v,mint)
                block(0,0,u,1,mint)
                block(0,0,u,v,"#9fdccb")
            else:
                block(0,0,u,v,mint)
        if kind!="plain":
            a=progress(t) if scene=="line" and kind=="both" else 1
            if a:
                L([point(0,0),point(a,a)],teal if kind=="both" and not boundary else blue,6)
                if boundary and focus not in ("gap","reverse"):
                    z=(max if focus=='either' else min)(u,v)
                    L([point(0,0),point(z,z)],teal,9)
        if boundary:
            dash(b,*point(u,0),*point(u,1),gold,3)
            dash(b,*point(0,v),*point(1,v),gold,3)
            T(x+u*w,y+29,labels[0],24,gold,True)
            T(x-36,y-v*w,labels[1],24,gold,True)
        b.rect(x,y-w,w,w,None,grey)
        arrow(b,x-4,y,x+w+27,y)
        arrow(b,x,y+4,x,y-w-26)
        T(x-19,y+25,0,24)
        T(x+w+48,y,"X",24,ink,True)
        T(x,y-w-48,"Y",24,ink,True)
        if not boundary or boundary[0]<.85:T(x+w,y+27,1,24)
        if not boundary or boundary[1]<.85:T(x-28,y-w,1,24)
    if scene in ("plane","line","tie","answer"):
        plane(281,412,270,"plain" if scene=="plane" else "both",None,None,None)
        T(740,219,"Separate timers",24,blue,True)
        b.rect(658,239,161,24,pale)
        if scene!="plane" and (scene!="line" or t>.3):
            T(740,314,"Shared timer",24,teal,True)
            L([(657,352),(816,352)],teal,6)
        return
    u,v=.25,.75
    labels=["u","v"]
    if scene=="compare":labels=["1/4","3/4"]
    elif scene=="cap":
        v=1
        labels=["u","1"]
    elif scene in ("test","single","gap","reverse","either","both"):
        u=v=.5
        labels=["1/2","1/2"]
    focus=scene
    if scene=="single":focus="both"
    if scene=="gap":focus="both" if t<.2 else "left" if t<.7 else "gap"
    if focus=="left":v=1;labels=["1/2","1"]
    if scene in ("cut","shared","separate","combine","compare"):
        for j,x in enumerate([131,604]):
            plane(x,383,222,"plain" if j else "line",(u,v),labels,focus)
            T(x+117,106,"Separate timers" if j else "Shared timer",22,ink,True)
    else:
        plane(348,415,284,"both",(u,v),labels,focus)
        if scene=="cap":
            T(768,244,"Deadline",24,ink,True)
            T(768,298,"2 s",28,gold,True)
            arrow(b,748,214,646,135,gold,4)
