def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line
    def lightrow(x,y,green):
        b.d.rounded_rectangle((x-143,y-44,x+143,y+44),10,fill=light,outline=grey,width=2)
        for k in range(3):
            bluegreen=k==green
            b.dot(x+(k-1)*90,y,33,teal if bluegreen else "#b62a29")
            T(x+(k-1)*90,y,"G" if bluegreen else "R",27,"white",True)
    if scene in ("lights","counts","condition","two"):
        if scene in ("counts","two"):
            for i in range(3):
                if scene=="two" or t>.25*i:lightrow(276,158+108*i,i)
            if scene=="counts":
                caption(b,697,181,["Two reds",("One green",teal),("Three positions",ink)])
            else:
                T(662,156,"Good",26,blue,True)
                T(816,156,"Faulty",26,gold,True)
                for i,label in enumerate(("Red","Green")):
                    y=238+i*84
                    T(532,y,label,25,ink)
                    panel(b,662,y,100,57,("1/4","3/4")[i],pale,blue)
                    panel(b,816,y,100,57,("3/4","1/4")[i],peach,gold)
        else:
            lightrow(280,249,2)
            if scene=="lights":caption(b,695,202,["Three tests",("Send back?",ink)])
            else:
                T(683,156,"Chance of red",30,ink,True)
                panel(b,684,233,322,72,"Good   1/4",pale,blue)
                panel(b,684,332,322,72,"Faulty   3/4",peach,gold)
        return
    if scene in ("prior","population"):
        T(480,137,"Production mix",32,ink,True)
        for i in range(5):
            panel(b,156+162*i,248,145,104,"Good" if i<4 else "Faulty",
                  pale if i<4 else peach,blue if i<4 else gold,28)
            T(156+162*i,347,"64" if scene=="population" else "1/5",30,ink,True)
        return
    weighted=scene not in ("rule","weighted")
    decision=scene in ("mlerror","maperror","balance")
    changed=scene in ("weighted","compare","balance") or scene=="rule" and not t
    title="Expected counts in 320 boards" if weighted else "Likelihoods"
    if scene=="weighted":title="Chance of each count within its group"
    if decision:title={"mlerror":"Errors under ML","maperror":"Errors under MAP",
                       "balance":"Decisions that change"}[scene]
    T(480,123,title,29,ink,True)
    T(195,192,"Red lights",26,ink,True)
    for j in range(4):
        x=371+j*137
        T(x,192,j,28,ink,True)
        if changed and j==2:b.rect(x-68,215,136,168,"white",ink)
        for i in range(2):
            y=259+82*i
            num=((27,27,9,1),(1,9,27,27))[i][j]
            val=num*(4 if weighted and not i else 1)
            if scene=="rule" and not t and j!=2:continue
            mark=(scene=="rule" and t>=.8 and i==int(j>=2) or scene=="map" and i==int(j==3))
            error=scene in ("mlerror","maperror") and i!=int(j>=(2 if scene=="mlerror" else 3))
            fill=peach if error else mint if mark else light if changed and j!=2 else (pale,"#f8efe9")[i]
            b.rect(x-62,y-37,124,74,fill,gold if error else teal if mark else None)
            T(x,y,str(val) if weighted else f"{val}/64",31,
              gold if error else teal if mark else grey if changed and j!=2 else ink,True)
        if scene=="map":
            repair=j>=(2 if scene=="rule" else 3)
            T(x,423,"Repair" if repair else "Keep",24,teal,True,on="!only in the last")
    T(195,259,"256 good" if scene=="weighted" else "Good",28,blue,True)
    T(195,341,"64 faulty" if scene=="weighted" else "Faulty",28,gold,True)
    if scene in ("mlerror","maperror"):
        T(480,423,"Wrong decisions",26,gold,True)
    if scene not in ("rule","weighted","compare","map","errors","mlerror","maperror","balance"):
        raise ValueError(scene)
