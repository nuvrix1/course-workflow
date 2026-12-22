def draw(b,scene,t):
    from itertools import combinations
    from worked.graphics import ink, blue, teal, grey, gold, pale, mint, peach, light, progress, panel, arrow, dash
    T,L,D=b.text,b.line,b.dot
    pots=[164+158*i for i in range(5)]
    if scene in ("seeds","seq","move","position","stop"):
        for i,x in enumerate(pots):
            b.d.polygon([(x-49,266),(x+49,266),(x+36,333),(x-36,333)],fill=peach,outline=gold,width=3)
            b.d.rounded_rectangle((x-56,249,x+56,270),4,fill=peach,outline=gold,width=3)
            T(x,375,i+1,28,ink,True)
            if scene in ("seeds","position","stop"):
                T(x,190,"?",45,gold if (scene=="position" and i==4) else grey,True)
        def seed(x,y,kind):
            if kind:
                L([(x,y),(x,y-81)],teal,7)
                for sign in (-1,1):
                    a=x+sign*23
                    z=y-39-25*(sign==1)
                    b.d.ellipse([a-23,z-16,a+23,z+16],fill=mint,outline=teal,width=3)
                    L([(x,z),(x+sign*30,z)],teal,3)
                D(x,y-82,9,teal)
                T(x,y-121,"S",28,teal,True)
            else:
                D(x,y-22,10,gold)
                T(x,y-121,"F",28,gold,True)
        if scene=="seeds":T(480,109,"Chance to sprout   2/3",24,teal,True)
        if scene=="position":T(480,109,"Exactly three sprouts",24,teal,True)
        if scene=="stop":arrow(b,109,110,843,110,teal,5,21)
        if scene in ("seq","move"):
            for i,x in enumerate(pots):
                if scene=="seq" and t<.1+.2*i:
                    T(x,190,"?",45,grey,True)
                    continue
                switched=scene=="move" and t>=.55
                if scene=="move" and i in (2,4):
                    b.d.rounded_rectangle((x-64,93,x+64,340),radius=8,outline=teal if switched else gold,width=3)
                seed(x,249,(i in (0,1,4)) if switched else i<3)
        return
    if scene in ("arrange","fixed","last","check"):
        patterns=sorted(combinations(range(5),3),key=lambda z:4 not in z)
        for i,pattern in enumerate(patterns):
            x,y=76+172*(i%5),181+145*(i//5)
            chosen=scene!="arrange" and 4 in pattern and (scene!="fixed" or t>(i+.4)/6)
            b.d.rounded_rectangle((x-13,y-38,x+138,y+38),5,fill=mint if chosen else light,
                                  outline=teal if chosen else grey,width=2)
            for j in range(5):
                T(x+31*j,y,"S" if j in pattern else "F",26,teal if j in pattern else gold,True)
                if chosen and j==4:L([(x+113,y+23),(x+135,y+23)],teal,4)
        T(480,429,"S   sprout                    F   failure",26,ink,True)
        return
    modes={"enough":[3,4,5],"opposite":[0,1,2],"sum":[0,1,2],"success":[3,4,5],
           "report":[3,4,5],"condition":[3,4,5]}
    for i in range(6):
        x=136+137*i
        use=i in modes[scene]
        need=scene not in ("opposite","sum")
        fill,color=(mint,teal) if need else (peach,gold)
        if scene=="condition" and i==3:fill,color=pale,blue
        panel(b,x,220,119,82,i,fill if use else light,color if use else grey,34)
        if scene in ("success","report","condition") and (i<=2 or scene in ("report","condition")):
            T(x,313,[1,10,40,80,80,32][i],26,color if use else grey,True)
    T(480,129,"Number of sprouts",27,ink,True)
    if scene in ("success","report","condition"):
        T(480,400,"Weights out of 243",24,ink,True)
    else:
        T(480,352,"Enough to fill the order" if scene=="enough" else "Too few seedlings",26,teal if scene=="enough" else gold,True)
