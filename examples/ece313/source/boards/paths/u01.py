def draw(b,scene,t):
    from itertools import combinations
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot

    def lamps(x,y,pair,r=18,ends=False):
        for i in range(4):
            xx=x+(i-1.5)*r*2.9
            col=gold if i in (0,3) and ends else blue
            D(xx,y,r,col if i in pair else grey)
            if i not in pair:D(xx,y,r-3,"white")
            else:D(xx-r*.21,y-r*.21,r/4,"white")
    if scene in ("panel","half","same","spaces","score"):
        if scene=="panel":
            lamps(480,215,(0,2),45,True)
            for i,side in enumerate(["Left end","Right end"]):
                x=480+(2*i-1)*196
                arrow(b,x,342,x,277,gold)
                T(x,387,side,31,ink,True)
        elif scene=="half":
            for j in range(2):
                x=261+438*j
                panel(b,x,187,344,92,("Left end","Right end")[j])
                T(x,283,"On   1/2",31,blue,True)
            T(480,386,"At least one?",30,ink,True)
        elif scene=="same":
            for j,pairs in enumerate([[(0,3),(1,2)],[(0,1),(2,3)]]):
                x=262+438*j
                T(x,144,("Together","One at a time")[j],29,ink,True)
                for i,pair in enumerate(pairs):lamps(x,233+i*119,pair,28,True)
        elif scene=="spaces":
            for j,(title,subtitle) in enumerate([("Outcome","One pair"),("Event","Some pairs"),("Probability","Total weight")]):
                panel(b,200+280*j,192,248,80,title)
                T(200+280*j,289,subtitle,28,ink)
            lamps(480,385,(1,3),21,True)
        else:
            for j,pair in enumerate([(0,1),(1,3),(0,3),(1,2)]):
                y=151+82*j
                lamps(329,y,pair,23,True)
                T(677,y,("−1","+1","0","0")[j],33,ink,True)
        return
    if scene in ("pairs","ends","dark","other","sides","compare","zeroes","finish"):
        if scene=="other":
            T(480,122,"Choose one from each side",29,ink,True)
            for i in range(2):
                panel(b,268+424*i,238,392,158,"",pale if i==0 else mint,blue if i==0 else teal)
            lamps(480,238,(0,2),62,True)
            return
        groups=[list(combinations(range(4),2)),[(i,j) for i in (0,1) for j in (2,3)]]
        for i,pairs in enumerate(groups):
            if i==1 and scene in ("pairs","ends","dark"):continue
            if i==0 and scene=="sides":continue
            x=260+i*418 if scene in ("compare","zeroes","finish") else 310
            T(x,125,("All pairs","One from each side")[i],26,ink,True)
            for j,pair in enumerate(pairs):
                if scene=="pairs" and j>6*t:continue
                y=175+48*j
                lamps(x,y,pair,16,True)
                val=int(3 in pair)-int(0 in pair)
                if scene=="compare":
                    if i==1 and j<3:
                        T(478,199+73*j,("Right only","Left only","Tie")[j],23,ink,True)
                        T(478,228+73*j,("+1","−1","0")[j],26,blue,True)
                elif scene in ("zeroes","finish"):
                    if scene!="zeroes" or j<6*t:
                        value=str(val**2) if scene=="finish" else ("+1" if val==1 else "−1" if val==-1 else "0")
                        T(x+135,y,value,25,teal if val else grey,True)
                elif scene=="dark" and pair==(1,2):
                    arrow(b,x+172,y,x+106,y,gold,4)
                elif scene=="ends" and pair==(0,3):
                    arrow(b,x+172,y,x+106,y,gold,4)
        if scene not in ("compare","zeroes","finish"):
            caption(b,710,190,{"pairs":["Order ignored",("Each pair once",blue)],
                "ends":["Overlap",("Both ends on",gold)],
                "dark":["Complement",("Both ends off",gold)],
                "sides":["Four pairs",("Both on?",gold)]}[scene])
        return
    if scene in ("count","flat","positive","null","zero","halve","rest","line"):
        if scene=="line":
            T(480,157,"Arrival time",31,ink,True)
            axes(b,162,322,620,94,"t","",[(0,0),(620,1)])
            b.rect(367,301,143,20,pale,blue)
            D(367,322,6,blue);D(510,322,6,blue)
            T(437,254,"Interval",27,blue,True)
        elif scene in ("halve","rest"):
            T(480,141,"Total probability    1",31,ink,True)
            x=106
            for j in range(3):
                w=748/(2**(j+1))
                if t>=j*.29:
                    b.rect(x,209,w,95,pale,blue)
                    T(x+w/2,256,"1/"+str(2**(j+1)),30,blue,True)
                x+=w
            b.rect(x,209,93.5,95,peach,gold)
            T(x+47,256,"?" if scene=="halve" else "1/8",29,gold,True)
            T(758,360,"Remainder",26,gold,True)
        else:
            T(480,143,{"count":"Number of tries","flat":"Equal shares?",
                       "positive":"One tenth per outcome","null":"Zero per outcome?",
                       "zero":"Zero total"}[scene],31,ink,True)
            for j in range(11):
                x=106+j*71
                if scene=="count" and j>11*t:continue
                T(x,320,j+1,26,ink)
                val={"count":"•","flat":"?","positive":"0.1","null":"0","zero":"0"}[scene]
                panel(b,x,241,65,67,val,peach if j==10 else pale,gold if j==10 else blue,26)
            T(898,321,"…",28)
        return
    if scene=="any":
        L([(91,375),(542,375)],ink,3)
        for x,distance,mass in zip((139,314,490),("−2","0","2"),("l","1 − l − r","r")):
            T(x,411,distance,29,ink,True)
            T(x,284,mass,30,blue,True)
            D(x,375,7,blue)
        caption(b,727,181,["Move by 2",("Left or right",blue),"Or stay still"],320)
        return
    if scene in ("values","fixed","weights","min","max","spread","extreme"):
        a={"values":None,"fixed":None,"weights":None,"min":0,"max":.25,
           "spread":.25*progress(t),"extreme":.5}[scene]
        L([(91,375),(542,375)],ink,3)
        for i,x in enumerate((139,314,490)):
            T(x,411,("−2","0","2")[i],29,ink,True)
            if a is None:
                T(x,284,("l","1 − l − r","r")[i] if scene=="weights" else "?",30,blue,True)
                D(x,375,7,blue)
            else:
                mass=(a,.5-2*a,.5+a)[i] if scene!="extreme" else (0,0,1)[i]
                bar(b,x,375,76,204*mass,teal if i==1 else blue)
                T(x,345-204*mass,f"{mass:.2f}",24,ink,True)
        if scene!="extreme":
            dash(b,402,375,402,148,gold,3)
            T(402,125,"Mean 1",25,gold,True)
        caption(b,727,181,{"values":["Mean   1",("Zero variance?",ink)],
            "fixed":["Zero variance",("Every step at 1",gold)],
            "weights":["Mean   1",("Right minus left",blue)],
            "min":["Move least",("l = 0",blue)],"max":["Always move",("r + l = 1",blue)],
            "spread":["Move both ways",("Mean fixed",gold)],"extreme":["Mean   2",("Every step at 2",blue)]}[scene],320)
        return
    if scene not in ("triangle","bend"):raise ValueError(scene)
    k=0 if scene=="triangle" else progress(t)
    def p(a,h):return 320+109*a,395-59*(h-k*a*a)
    xs=[j/50 for j in range(-100,101)]
    lo=[p(a,2*abs(a)) for a in xs]
    hi=[p(a,4) for a in xs]
    b.d.polygon(lo+hi[::-1],pale)
    L(lo,blue,4);L(hi,teal,4)
    L([(320,395),(320,151)],ink,2)
    L([(97,395),(555,395)],ink,2)
    T(318,123,"Second moment" if not k else "Variance" if k==1 else "",26,ink,True)
    for v in (-2,0,1,2):T(320+109*v,423,str(v).replace("-","−"),25,ink)
    L([p(1,2),p(1,4)],gold,6)
    T(591,396,"μ",28,ink)
    caption(b,756,179,["Mean   1",("2 to 4",blue,"!four by moving" if scene=="triangle" else None),
                       ("1 to 3",gold) if k==1 else None],287)
