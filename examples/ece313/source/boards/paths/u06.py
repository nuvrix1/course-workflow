def draw(b,scene,t):
    from math import exp, log
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("updates","patterns","quiet","areas","units","compare","end"):
        if scene=="units":
            for i,(left,right) in enumerate([("Arrivals","Waiting time"),("Seconds","Minutes"),("Tail area","Cutoff")]):
                y=153+i*115
                panel(b,232,y,324,76,left,pale,blue)
                panel(b,715,y,324,76,right,mint,teal)
                arrow(b,405,y,542,y)
            return
        for i,(label,col,bg) in enumerate([("Regular",blue,pale),("Random",teal,mint)]):
            y=186+i*153
            panel(b,183,y,215,93,label,bg,col,29)
            if scene=="patterns":
                L([(348,y),(867,y)],ink,3)
                for h in ([0,10,20] if i==0 else [.5,6,7,15,19]):
                    x=347+26*h
                    D(x,y,12,col)
                    if not i:T(x,y+41,h,23,col)
                if i:T(606,y+57,"One possible record",23,teal)
                else:T(606,y-49,"Minutes",24,blue)
            elif scene in ("quiet","areas"):
                x=354
                T(513,y-49,"No update",25,grey,True)
                T(778,y-49,"By 8?",25,gold,True)
                b.rect(x,y-21,321*progress(t,0,.7),42,light,grey)
                b.rect(x+321,y-21,107,42,peach,gold)
                for j in (0,6,8):T(x+53.5*j,y+48,j,23,ink)
            else:
                val={"updates":"Mean wait   5 min","compare":"90% by when?",
                     "end":("9 min","11.51 min")[i]}[scene]
                T(602,y,val,34,col,True)
        if scene=="end":T(480,422,"90% chance of an update",25,ink,True)
        return
    if scene in ("hours","sum","fixed","multiply","cancel","places","any","reverse","future"):
        T(480,122,{"hours":"Three minutes","sum":"Total   4","fixed":"Total   4","multiply":"Means",
                   "cancel":"Fixed total","places":"One possible set of locations","any":"Total   n",
                   "reverse":"First minute observed","future":"Only A is known"}[scene],27,ink,True)
        rates=scene in ("hours","multiply")
        if rates or scene=="sum":
            labels=("A","B") if scene!="multiply" else ("Mean λ","Mean 2λ")
        elif scene in ("reverse","future"):labels=("A = 1","B = ?" if scene=="reverse" else "B ∼ Poisson(2λ)")
        elif scene=="any":labels=("A","n − A")
        else:labels=("A = 1","B = 3")
        for j,(x,w,col,bg) in enumerate([(120,240,blue,pale),(360,480,teal,mint)]):
            b.rect(x,220,w,102,bg,col)
            T(x+w/2,176,labels[j],28,col,True)
        for j in range(4):T(120+j*240,351,j if j!=3 else "3 min",24,ink,True)
        if scene in ("fixed","cancel","places","reverse","future"):
            for k,loc in enumerate([.64,1.14,1.77,2.64]):
                if k and scene in ("reverse","future"):continue
                if scene=="places" and t<.18*k:continue
                D(120+240*loc,271,14,blue if k==0 else teal)
        if scene in ("cancel","places","any"):
            T(240,414,"1/3",26,blue,True)
            T(600,414,"2/3",26,teal,True)
        return
    if scene in ("lookup","between","upper"):
        q=scene=="upper"
        T(480,139,("Q table     right tail" if q else "Φ table     left tail"),30,ink,True)
        for i,txt in enumerate(["z","+0.04","+0.05","+0.06","+0.07"]):
            x=151+163*i
            focus=i in (2,3) and scene!="lookup"
            T(x,221,txt,27,ink,True)
            values=["2.0","0.02068","0.02018","0.01970","0.01923"] if q else ["2.0","0.97932","0.97982","0.98030","0.98077"]
            panel(b,x,293,156,75,values[i],peach if focus else pale,gold if focus else blue,26)
            if focus:T(x,367,("2.05","2.06")[i-2],25,gold,True)
        if scene=="between":T(480,426,"Find 0.98000",24,teal,True)
        return
    if scene in ("gauge","undo","central","divide","width","check"):
        x,y=477,388
        centre=scene in ("central","divide","width","check")
        wide=scene in ("central","divide","width")
        z=2.32635 if wide else 2.05375
        X=lambda v:x+102*v
        Y=lambda v:y-216*exp(-.5*v**2)
        for k in range(-375,376):
            v=k/100
            out = (abs(v) if centre else v)>z
            L([(X(v),y),(X(v),Y(v))],gold if out else pale,2)
        L([(X(v/100),Y(v/100)) for v in range(-375,376)],blue,4)
        arrow(b,79,y,879,y)
        for k in ([1,-1] if centre else [1]):
            dash(b,X(k*z),y,X(k*z),251,gold,3)
            label="?" if scene=="central" else "1%" if wide else "2%"
            T(X(k*z)+k*58,219,label,29,gold,True)
            txt="?" if scene in ("central","gauge") else "c" if scene=="undo" else ("36 − a" if k==-1 else "36 + a") if scene=="width" else ("−z" if k==-1 else "z")
            T(X(k*z),419,txt,25,gold,True)
        T(x,420,36 if scene not in ("divide","check") else 0,24,ink,True)
        T(x,126,"Mean   36      SD   1.5" if scene in ("undo","gauge") else "Central area?" if scene=="check" else "Central 98%",28,ink,True)
        return
    if scene not in ("regular","slice","poisson","survive","firstcut","deadline"):raise ValueError(scene)
    x,y,w,h=124,382,549,227
    xspan=15 if scene in ("firstcut","deadline") else 10
    X=lambda v:x+w*v/xspan
    uniform=scene in ("regular","slice")
    if uniform:
        b.rect(x,y-.4*h,w,.4*h,light,grey)
        T(x-35,y-.4*h,"0.1",23,grey,True)
        if scene=="slice":
            b.rect(X(6),y-h,X(10)-X(6),h,pale,blue)
            b.rect(X(6),y-h,X(8)-X(6),h,teal)
            dash(b,x,y-h,X(6),y-h,blue)
            T(x-38,y-h,"0.25",23,blue,True)
            T(X(7),y-107,"1/2",27,"white",True,on="!one half")
        T(287,116,"Uniform wait",27,ink,True)
        caption(b,826,181,["Time left",("4 min" if scene=="slice" else "?",blue)],185)
        labels=(0,6,8,10)
    else:
        if scene in ("firstcut","deadline"):
            v=5*log(10)
            Y=lambda u:y-h*exp(-u/5)
            L([(X(k/10),Y(k/10)) for k in range(151)],teal,4)
            L([(x,y-h),(X(10),y),(X(15),y)],blue,4)
            sweep=scene=="firstcut"
            cut=9*t if sweep else 9+(v-9)*t
            dash(b,x,y-h*.1,X(cut),y-h*.1,gold,3)
            T(x-34,y-h*.1,"0.1",23,gold,True)
            T(x-34,y-h,"1",23,ink,True)
            if sweep:
                D(X(cut),y-h*.1,7,gold)
            else:
                D(X(9),y-h*.1,7,blue)
                D(X(cut),Y(cut),8,gold)
            if t==1 or not sweep:
                dash(b,X(9),y-32,X(9),y-98,blue,2)
                T(X(9),y-119,"?" if sweep else "9",24,blue,True)
            if not sweep and t==1:
                dash(b,X(v),y-32,X(v),y-98,gold,2)
                T(X(v),y-119,"?",24,gold,True)
            caption(b,821,185,["Wait",("Regular",blue),("Random",teal)],190)
            labels=(0,5,10,15)
            T(286,117,"Survival probability",25,ink,True)
        else:
            for j in range(5):
                z=150+118*j
                b.rect(z,237,118,87,light if j<3 else mint if j<4 else "white",grey if j<3 or j==4 else teal)
                T(z,357,2*j,25,ink,True)
            T(740,357,10,25,ink,True)
            T(325,177,"No update",29,grey,True)
            T(572,177,"0.4 expected",25,teal,True)
            if scene=="survive":T(564,281,"≥ 1",27,teal,True)
            T(477,424,"Random sensor   •   Minutes",25,ink,True)
            return
    axes(b,x,y,w,h,"t","",[(w*v/xspan,v) for v in labels])
