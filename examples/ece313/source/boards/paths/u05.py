def draw(b,scene,t):
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("kiosk","threshold","priors","goals"):
        if scene=="goals":
            for j,(left,right) in enumerate([("Readings","Evidence"),("Decision rule","Mistakes"),("Time limit","Warning")]):
                y=155+j*108
                panel(b,237,y,325,78,left,pale,blue)
                if t>.26*j:
                    arrow(b,410,y,550,y)
                    panel(b,724,y,325,78,right,mint,teal)
            return
        for i,(label,bg,col) in enumerate([("Normal",pale,blue),("Slow",mint,teal)]):
            y=191+143*i
            panel(b,237,y,285,95,label,bg,col,31)
            for j in range(3 if not i else 1):
                b.rect(418+82*j,y-29,76,58,bg,col)
            T(751,y,("3/4","1/4")[i],33,col,True)
        T(539,119,"Prior probability",25,ink,True)
        if scene=="kiosk":T(480,420,"Print time T     1, 2 or 3 seconds",27,ink,True)
        return
    if scene in ("rules","predict"):
        for i in range(2):
            y=182+i*158
            panel(b,186,y,233,90,["T > 2","T ≥ 2"][i],pale,blue,34)
            for j in range(3):
                x=451+j*168
                lit=j>=2-i
                T(x,y-51,str(j+1)+" s",23,ink)
                D(x,y+14,34,gold if lit else grey)
                if not lit:D(x,y+14,30,"white")
                T(x,y+14,"On" if lit else "Off",23,"white" if lit else grey,True)
        return
    if scene in ("table","after","include","both","error","change","different"):
        two=scene in ("include","both","change","different")
        for i,row in enumerate([["Normal (0)","0.6","0.3","0.1"],["Slow (1)","0.2","0.3","0.5"]]):
            y=230+89*i
            T(188,y,row[0],28,(blue,teal)[i],True)
            for j in range(3):
                x=404+181*j
                if not i:T(x,152,str(j+1)+" s",26,ink,True)
                lit=scene!="table" and j>=2-int(two)
                panel(b,x,y,155,72,row[1+j],peach if lit else (mint if i else pale),gold if lit else (teal if i else blue))
        if scene!="table":T(480,412,"Light on    T ≥ 2" if two else "Light on    T > 2",29,gold,True)
        return
    if scene in ("tones","other","ordered","second","ratio","logs"):
        rows=[("Usual  (0)",["1/4","1/2","1/4"],blue,pale),
              ("Second  (1)",["1/8","3/8","1/2"],teal,mint),
              ("Ratio",["1/2","3/4","2"],gold,peach)]
        nr=1 if scene=="tones" else 3 if scene in ("ratio","logs") else 2
        for i,(label,nums,col,bg) in enumerate(rows[:nr]):
            y=203+82*i
            T(181,y,label,26,col,True)
            for j,num in enumerate(nums):
                x=394+j*179
                if not i:T(x,131,["Low","Medium","High"][j],26,ink,True)
                fade=scene=="ordered" and i>0 or scene=="second" and i==0
                panel(b,x,y,154,67,num,light if fade else bg,grey if fade else col)
        if scene in ("ordered","second","ratio","logs"):
            T(480,433,"H   L   M   H   H" if scene!="logs" else "n readings, counts by value",25,ink,True)
        return
    if scene in ("sequence","howmany","counts","caution"):
        orders=["HLMHH","HHLMH","MHHHL"] if scene!="caution" else ["HHHLM","HLHMH"]
        if scene=="sequence":orders=orders[:1]
        for i,order in enumerate(orders):
            y=163+101*i
            for j,symbol in enumerate(order):
                x=129+j*88
                if scene=="sequence" and t<.16*j:continue
                col,bg={"H":(teal,mint),"L":(blue,pale),"M":(gold,peach)}[symbol]
                panel(b,x,y,77,72,symbol,bg,col,30)
        if scene=="caution":
            caption(b,708,163,["Same counts",("Runs differ",gold)],300)
            T(480,389,"Does the last value affect the next?",29,ink,True)
        else:
            caption(b,713,139,["Counts",("Low   1",blue),("Medium   1",gold),("High   3",teal)],301)
            if scene=="counts":T(480,431,"5 × 4 = 20 orders",25,ink,True)
            if scene=="sequence":T(294,305,"One ordered record",27,ink,True)
        return
    if scene not in ("window","closed","take","strict","tails","read","reconcile"):
        raise ValueError(scene)
    x,y,w,h=133,392,485,238
    X=lambda z:x+w*(z+4)/8
    Y=lambda p:y-p*h
    axes(b,x,y,w,h,"u","F(u)",[(w*.25,"−2"),(w*.75,"2")],[(h,1)])
    for seg in [[(-4,0),(-3,0),(-2,.1)],[(-2,.3),(2,.7)],[(2,.9),(3,1),(4,1)]]:
        L([(X(a),Y(v)) for a,v in seg],blue,5)
    active={"closed":[.9] if t else [],"take":[.1,.9] if t else [.9],
            "read":[.3,.7] if t>.5 else [.3] if t else [],
            "reconcile":[.1,.3,.7,.9]}.get(scene,[])
    for a,p in [(-2,.1),(-2,.3),(2,.7),(2,.9)]:
        hue=gold if p in active else blue
        if p in active:
            extent=t if scene=="closed" or scene=="take" and p==.1 else (
                min(2*t,1) if p==.3 else 2*t-1) if scene=="read" else 1
            dash(b,X(a),Y(p),X(a)+(x-X(a))*extent,Y(p),gold,3)
            on={("closed",.9):"!nine tenths",("take",.1):"one tenth",
                ("read",.3):"three tenths",("read",.7):"seven tenths"}.get((scene,p))
            if extent>=1:T(x-35,Y(p),str(p),23,gold,True,on=on)
        D(X(a),Y(p),9,hue)
        if p in (.1,.7):D(X(a),Y(p),5,"white")
    caption(b,793,168,{"window":["Accept",("|X| ≤ 2",teal)],"closed":["Accept",("−2 ≤ X ≤ 2",teal)],
        "take":["Keep both ends",("−2 ≤ X ≤ 2",teal)],"strict":["Fail",("X² ≥ 4",gold)],
        "tails":["Fail",("X² ≥ 4",gold)],
        "read":["Two tails",("X ≤ −2",teal),("X ≥ 2",teal)],
        "reconcile":["Both events",("Two jumps",blue),("0.2 + 0.2",gold)]}[scene],237)
