def draw(b,scene,t):
    from worked.graphics import ink, blue, gold, grey, teal, pale, peach, mint, light, progress, panel, arrow, dash
    T,L,D=b.text,b.line,b.dot
    cards=[194,387,580,773]
    palette=[(pale,blue),(peach,gold),(mint,teal),(light,ink)]
    if scene in ("ticket","report","outside","others","finish"):
        for i,x in enumerate(cards):
            bg,fg=palette[i]
            panel(b,x,178,160,133,"",bg,fg)
            T(x,152,"ABCD"[i],34,fg,True)
            T(x,210,["−3","−1","+1","?"][i],30,ink,True)
        if scene=="ticket":
            T(480,357,"Average score   =   0",27,ink,True)
            return
        vals={"report":["2b","b","3b","?"],"outside":["2b","b","3b","?"],
              "others":["2b","0.1","3b","?"],"finish":["0.2","0.1","0.3","d"]}
        for i,x in enumerate(cards):
            T(x,287,vals[scene][i],28,ink,True)
        if scene=="outside":
            L([(387,322),(387,345),(580,345),(580,322)],teal,4)
            T(480,392,"B and C together   40%",26,teal,True,on="the other letters")
        else:
            L([(194,322),(194,345),(773,345),(773,322)],blue,4)
            T(480,391,"A and D together   60%",26,blue,True)
        return
    if scene in ("balances","loss","solve","merge"):
        T(482,118,"Expected counts per ten tickets",26,ink,True)
        letters="AABCCCDDDD"
        for j,x in enumerate(116+81*i for i in range(10)):
            i="ABCD".index(letters[j])
            bg,fg=palette[i]
            panel(b,x,224,72,88,letters[j],bg,fg,28)
            value=["−3","−1","+1","+1" if scene=="merge" else "m"][i]
            T(x,315,value,26,ink,True)
        T(480,403,"Score per ticket",24,grey,True)
        return
    # Each colored segment is one letter's probability, including the two
    # that share a score in the original game.
    x=lambda k:480+129*k
    base=381
    arrow(b,65,base,907,base)
    for j in range(-3,4):
        L([(x(j),base),(x(j),base+7)],ink,3)
        T(x(j),base+28,str(j).replace("-","−"),24,ink)
    T(879,438,"Score",23,ink,True)
    T(210,115,"Probability",27,ink,True)
    for i,(k,h) in enumerate(zip([-3,-1,1,1],[.2,.1,.3,.4])):
        bg,fg=palette[i]
        split=scene=="again" and i==3
        left=x(k+(progress(t,0,.58) if split else 0))-47
        shift=progress(t,.58,1) if split else 0
        top=base-335*(h+(.3*(1-shift) if i==3 else 0))
        b.rect(left,top,94,335*h,bg,fg)
        T(left+47,top+167*h,"ABCD"[i],24,fg,True)
        if i<2 or scene=="again" and t>=1 or i==3 and scene not in ("pmf","again"):
            T(left+47,top-27,"0.7" if i==3 and scene!="again" else str(h),26,ink,True)
    if scene=="pmf":
        T(782,209,"D   0.4",25,ink,True)
        T(782,337,"C   0.3",25,teal,True)
