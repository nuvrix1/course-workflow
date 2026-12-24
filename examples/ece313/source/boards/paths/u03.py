def draw(b,scene,t):
    from worked.graphics import (arrow, dash, panel, caption, progress, bar,
                                 blue, pale, teal, mint, gold, peach, grey, light, ink)
    T,L,D=b.text,b.line,b.dot
    if scene in ("links","log","experiment","change","tries","again","counts","meanwait"):
        if scene=="tries":
            for j in range(2):
                y=181+157*j
                T(206,y,("Fixed tries","Fixed successes")[j],28,ink,True)
                for i in range(5 if j==0 else 4):
                    x=437+104*i
                    panel(b,x,y,78,78,("×","✓","×","✓","?")[i],
                          mint if i in (1,3) else light,teal if i in (1,3) else grey,33)
            return
        if scene in ("links","again"):
            panel(b,166,266,170,112,"File",light,ink,35)
            for i in range(2):
                y=179+i*172
                col=(blue,teal)[i]
                arrow(b,252,266,359,y,col)
                panel(b,477,y,224,98,("A   3/4","B   3/4")[i],(pale,mint)[i],col,31)
                arrow(b,594,y,735,266,col)
                D(263+81*progress(t),266+(y-266)*progress(t),8,col)
            panel(b,817,266,158,116,"Receiver",light,ink,27)
            return
        if scene in ("counts","meanwait"):
            T(480,134,"Pairs sent",32,ink,True)
            for j in range(3):
                x=221+259*j
                T(x,200,"Round "+str(j+1),25,ink,True)
                for k in range(2):
                    failed=(j<2 and scene=="counts")
                    panel(b,x,255+k*75,174,58,"Lost" if failed else "?",peach if failed else pale,gold if failed else blue)
            if scene=="meanwait":T(480,415,"Success on each round   15/16",26,teal,True)
            return
        T(192,135,"Link A",26,blue,True)
        T(458,135,"Link B",26,teal,True)
        T(733,135,"Logged?",26,ink,True)
        for i in range(4):
            y=198+i*68
            for j,success in enumerate((i<2,i%2==0)):
                panel(b,192+266*j,y,188,56,"Delivered" if success else "Lost",pale if success else light,blue if success else grey,25)
            hidden=scene=="experiment" and i==3
            if not hidden:
                T(733,y,"Yes" if i<3 else "No",28,teal if i<3 else gold,True)
            if i==3 and scene in ("change","experiment"):L([(73,y),(819,y)],gold,4)
        return
    if scene in ("grid","select","first","effect","test"):
        T(279,114,"Link B",26,teal,True)
        T(81,284,"A",27,blue,True)
        for i in range(4):
            for j in range(4):
                x,y=181+j*72,175+i*72
                legal=scene=="grid" or (i<3 if scene=="first" else i!=3 or j!=3)
                if scene=="effect":legal=i==3 and j!=3
                b.rect(x-32,y-32,64,64,mint if legal and j<3 else pale if legal else light)
                if legal:
                    T(x,y,("✓" if i<3 else "×")+("✓" if j<3 else "×"),27,teal if j<3 else blue,True)
                else:L([(x-25,y+25),(x+25,y-25)],grey,3)
        caption(b,692,155,{"grid":["Equally likely cells",("✓   Delivered",teal),("×   Lost",grey)],
            "select":["Logged",("Count B deliveries",teal)],
            "first":["A delivered",("Count B deliveries",teal)],
            "effect":["A lost, logged",("B delivered",teal)],
            "test":["Delivery of B",("Logged   4/5",teal),("Also A   3/4",blue)]}[scene],382)
        T(705,388,"First symbol A, second B",23,grey)
        return
    if scene in ("retry","renew","mean","solve","square","expand","average"):
        T(475,122,"First try",27,ink,True)
        header="Mean tries" if scene in ("mean","solve") else "Squared tries" if scene=="average" else "Total tries T"
        T(772,122,header,27,ink,True)
        panel(b,148,277,172,83,"Try",pale,blue,31)
        for i,txt in enumerate(("Success","Failure")):
            y=205+156*i
            col=(teal,gold)[i]
            arrow(b,235,277,382,y,col)
            failure="1 − p" if scene in ("retry","renew") else "q"
            T(295,y-12+i*23,("p",failure)[i],26,col,True)
            panel(b,476,y,179,78,txt,(mint,peach)[i],col,28)
            arrow(b,568,y,644,y,grey)
            val="1" if i==0 else {"retry":"?","renew":"1 + U","mean":"1 + m","solve":"1 + m",
                                  "square":"1 + U","expand":"1 + U","average":"(1 + U)²"}[scene]
            panel(b,772,y,239,78,val,light,ink,28)
        return
    if scene in ("second","variance"):
        panel(b,237,227,339,113,"Mean   1/p",pale,blue,31)
        panel(b,713,227,345,113,"Second moment   a",mint,teal,30)
        T(480,361,"q = 1 − p" if scene=="second" else "Variance   a − m²",34,ink,True)
        return
    if scene in ("sum","root"):
        T(480,135,"Wait for four successes",31,ink,True)
        for i in range(4):
            x=194+i*191
            panel(b,x,236,150,88,"T"+"₁₂₃₄"[i],mint,teal,36)
            if i<3:T(x+95,236,"+",29,ink)
            if scene=="root":T(x,327,"q / p²",27,blue,True)
        T(480,402,"Add variances" if scene=="root" else "Combine the spreads?",27,blue,True)
        return
    raise ValueError(scene)
