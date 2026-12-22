def draw(b,scene,t):
    from worked.graphics import blue, teal, ink, gold, pale, grey, peach, mint, light, progress, panel, dash, arrow
    T,L,D=b.text,b.line,b.dot
    index="₁₂₃₄"
    if scene in ("pairs","local","noise","opposite"):
        b.d.rounded_rectangle((114,109,848,401),16,outline=grey,width=2)
        shared=scene!="pairs"
        for i in range(3):
            center=253+228*i
            T(center,142,("Machine "+str(i+1)) if not shared else "D"+index[i],27,ink,True)
            if shared:
                arrow(b,center-22,161,center-53,206)
                arrow(b,center+22,161,center+53,206)
                if scene!="local":T(center+72,179,"×3",20,ink,True)
                arrow(b,center-22,324,center-53,273,teal,3)
                arrow(b,center+22,324,center+53,273,gold,3)
            movement=progress(t) if scene=="opposite" else 0
            for j in range(2):
                x=center-52+104*j
                label=("Y" if j else "X")+index[i]
                panel(b,x,238,94,57,label,pale if not j else peach,blue if not j else gold,29)
                if shared:
                    T(x+(20 if j else -20),297,"−" if j else "+",28,gold if j else teal,True)
                if scene=="opposite" and movement>.12:
                    xx=x+(29 if j else -29)
                    arrow(b,xx,238+13*(1-2*j),xx,238+(13-26*movement)*(1-2*j),gold if j else blue,3,9)
        if shared:
            L([(214,326),(748,326)],teal,4)
            panel(b,481,367,278,48,"Shared offset C",mint,teal,24)
        else:
            T(480,339,"Add all X values.    Add all Y values.",28,blue,True)
        return
    if scene in ("same","other","common"):
        different=scene!="same"
        for i,x in enumerate([271,688]):
            is_y=i==1
            sub=index[i if different else 0]
            T(x,135,("Y" if is_y else "X")+sub,34,ink,True)
            panel(b,x,225,244,69,("3 " if is_y else "")+"D"+sub,pale,blue)
            panel(b,x,348,244,69,"− C" if is_y else "+ C",peach,gold)
        if not different:
            arrow(b,402,225,556,225,blue)
        elif scene=="common":
            dash(b,402,225,556,225)
            L([(459,204),(502,246)],gold,4)
            L([(459,246),(502,204)],gold,4)
        if scene!="other":arrow(b,402,348,556,348,gold)
        return
    if scene in ("array","total","four","edge","sign"):
        count=3 if scene in ("array","total","four") or scene=="edge" and t<.14 else 4
        for j in range(count):
            T(331+114*j,112,"Y"+index[j],27,ink,True)
            T(223,178+72*j,"X"+index[j],27,ink,True)
        for i in range(count):
            for j in range(count):
                paired=i==j
                show=scene!="array" or (paired and t>i/3)
                fresh=i==3 or j==3
                if scene=="edge" and fresh:
                    show=t>=(.3 if paired else .6 if i==3 else .88)
                panel(b,331+114*j,178+72*i,108,65,("2" if paired else "−1") if show else "?",
                     (mint if paired else peach) if show else light,
                     (teal if paired else gold) if show else grey,30)
        return
    if scene in ("collect","variance"):
        for i in range(3):
            y=158+80*i
            T(122,y,"X"+index[i],27,ink,True)
            panel(b,261,y,170,64,"D"+index[i]+" + C",pale,blue,26)
            T(578,y,"Y"+index[i],27,ink,True)
            panel(b,729,y,197,64,"3D"+index[i]+" − C",peach,gold,26)
        for i in range(2):
            x=260+464*i
            L([(x-156,361),(x+156,361)],ink,3)
            T(x,401,("3S − 3C" if i else "S + 3C") if scene=="variance" else "?",29,gold if i else blue,True)
        return
    raise ValueError(scene)
