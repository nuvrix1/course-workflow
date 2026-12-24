def draw(b,scene,t):
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("truck","times","offer","two","questions","merge","scatter",
                 "change","newtime","squares","shifted","trade"):
        if scene in ("truck","questions","change"):
            changed=scene=="change"
            T(480,137,"Arrival relative to the original promise (min)",28,ink,True)
            x=414
            sx=90
            L([(116,347),(843,347)])
            for v in (-2,0,2,4):
                xx=x+v*sx
                L([(xx,339),(xx,357)])
                T(xx,382,str(v).replace("-","−"),27,ink)
            mark=x+(180*progress(t) if changed else 0)
            dash(b,mark,345,mark,222,gold,3)
            T(mark,194,"Promised time",26,gold,True)
            tx=x-200+490*progress(t) if not changed else 774
            b.rect(tx-68,257,92,55,pale,blue)
            b.rect(tx+24,274,39,38,blue)
            for a in (-42,37): D(tx+a,320,14,ink)
            return
        if scene=="trade":
            for j,name in enumerate(["Promise","Avg. refund","Mean square error"]):
                T(167+j*308,140,name,27,ink,True,297)
            for j,row in enumerate([("Original","$1.00","6 min²"),("2 min later","$0.50","10 min²")]):
                for i,value in enumerate(row):
                    panel(b,167+i*308,229+j*111,247,78,value,
                          pale if not j or not i else mint if i==1 else peach,
                          blue if not j or not i else teal if i==1 else gold,30)
            return
        delay=scene in ("newtime","shifted")
        cost=scene in ("merge","scatter","newtime")
        for i,title in enumerate(["Error (min)","Probability","Refund" if cost else
                                 "Squared error" if scene in ("squares","shifted") else ""]):
            if title:T([231,493,743][i],127,title,27,ink,True)
        for i,x in enumerate([-2,0,4]):
            y=202+i*91
            v=x-(2 if delay else 0)
            panel(b,231,y,190,69,str(v).replace("-","−"),pale,blue,32)
            T(493,y,"1/2" if i==0 else "1/4",30,ink,True)
            if scene in ("times","two"):
                T(743,y,["Early","On time","Late"][i],28,teal,True)
            elif scene=="offer":
                T(743,y,"?",31,teal,True)
                if i==0:T(743,127,"Refund",27,ink,True)
            elif t>.17*i:
                panel(b,743,y,178,69,"$"+str(max(v,0)) if cost else str(v*v),mint,teal,29)
        return
    if scene in ("sort","reports","overlap","subtract","replace","total","wrong","negative"):
        for k in range(4):
            x=214+178*k
            T(x,136,"ABCD"[k],33,blue,True)
            if scene=="sort":
                b.rect(x-57,188,114,190,pale,blue)
                arrow(b,x,208,x,354,blue)
        if scene=="sort":return
        for j,(cols,val) in enumerate([((0,1),"0.5"),((1,2),"0.4"),((0,2),"1" if scene in ("wrong","negative") else "0.7")]):
            y=209+74*j
            if scene=="reports" and 3*t<=j:continue
            T(96,y,val,27,ink,True)
            for k in range(4):
                x=214+178*k
                hit=k in cols
                focus=scene in ("overlap","subtract") and k==1 and hit
                if not hit:b.rect(x-72,y-31,144,62,light)
                else:
                    panel(b,x,y,144,62,"abcd"[k],mint if focus else pale,teal if focus else blue,27)
                    if scene in ("subtract","negative") and k in (0,2):
                        fraction=progress(t,0,.5) if k==0 else progress(t,.5,1)
                        if fraction>0:
                            L([(x-37,y+16),(x-37+74*fraction,y+16-32*fraction)],gold,4)
            if scene in ("subtract","negative"):
                T(36,y,"−" if j==2 else "+",25,gold,True)
        if scene in ("replace","total"):
            for j,val in enumerate(["0.4","0.1","0.3","?"]):
                if scene=="replace" and j!=1:val="?"
                T(214+178*j,426,val,26,teal,True)
        return
    if scene in ("instruments","audit"):
        # Keep the two probability laws in view when comparing squared costs.
        T(485,112,"Target   5",28,ink,True)
        for j,values in enumerate(((1,5),(2,2,2,2,7))):
            x=240+j*477
            T(x,175,("Instrument A","Instrument B")[j],27,ink,True)
            for i,reading in enumerate(values):
                xx=x+(i-(len(values)-1)/2)*76
                panel(b,xx,251,66,64,reading,pale if j==0 else mint,blue if j==0 else teal,27)
            T(x,327,"Each box has weight "+("1/2","1/5")[j],24,grey)
        T(479,412,"Mean   3             Variance   4",27,ink,True)
        return
    if scene in ("offset","cost","center","expand","vanish","test","best"):
        if scene in ("test","best"):
            point=lambda x,c:(153+61*x,394-17*c)
            pts=[point(j/20,4+(j/20-3)**2) for j in range(121)]
            axes(b,153,394,366,234,"b","Cost",[(0,0),(183,3),(305,5)],[(68,4),(136,8)])
            L(pts,blue,5)
            target=5 if scene=="test" else 5-2*progress(t)
            cost=4+(target-3)**2
            dash(b,*point(target,0),*point(target,cost),teal)
            dash(b,*point(0,cost),*point(target,cost),teal)
            D(*point(target,cost),8,gold)
            caption(b,740,193,["Target  %.1f"%target,("Mean   3",teal),("SD   2",ink)],294)
            return
        axes(b,120,369,675,0,"", "",[(110,"b"),(345,"3"),(632,"X")])
        for j,(x,lbl,col) in enumerate([(230,"Target",blue),(465,"Mean",teal),(752,"Reading",ink)]):
            if scene in ("offset","cost") and j==1:
                T(472,129,"Mean   3         SD   2",27,ink,True)
            D(x,369,8,col)
            T(x,305,lbl,26,col,True)
        if scene in ("center","expand","vanish"):
            for x,x2,label,col in [(230,465,"μ − b",blue),(465,752,"X − μ",teal)]:
                arrow(b,x,213,x2-5,213,col,4)
                T((x+x2)/2,173,label,28,col,True)
        else:
            arrow(b,230,221,752,221,grey,3)
            T(487,181,"X − b",26,grey,True)
        return
    raise ValueError(scene)
