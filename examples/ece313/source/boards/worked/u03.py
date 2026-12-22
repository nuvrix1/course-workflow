def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line
    styles=[(pale,blue),(mint,teal),(peach,gold)]
    repeat=scene=="other"
    if repeat:scene="ratio"
    if scene in ("schedule","guess","prefix","attempt","general","select","series","ratio"):
        emphasis=scene in ("select","series","ratio")
        T(475,140,{"schedule":"Keep trying until delivery",
                   "guess":"Success on each try   1/2",
                   "prefix":"Failures required before each slot",
                   "attempt":"First success on attempt 4",
                   "general":"Count the failures first",
                   "select":"Delivery on A",
                   "series":"Possible first successes on A",
                   "ratio":"Three extra failures between A slots"}[scene],30,ink,True)
        for i in range(9):
            x=104+92*i
            fill,col=styles[i%3]
            dim = (emphasis and i%3) or (scene in ("attempt","general") and i>3)
            T(x,212,i+1,25,grey if dim else ink,True)
            panel(b,x,277,78,73,"ABC"[i%3],light if dim else fill,grey if dim else col,36)
            if scene=="prefix" and i<=2 and t>=i*.31:
                T(x,365,i,35,col,True)
            if scene in ("attempt","general") and i<=3 and t>=i*.24:
                T(x,363,("×" if i<3 else "✓"),41,gold if i<3 else teal,True)
            if emphasis and not i%3 and t>=i*.11:
                if scene=="ratio":
                    T(x,360,"1/"+str(2**(i+1)),28,col,True)
                else:
                    b.dot(x,361,12,col)
            if scene=="ratio" and i in (0,3) and t>.29+i*.14:
                arrow(b,x+56,353,x+218,353,gold,4)
                T(x+137,391,"× 1/8",25,gold,True,on=None if repeat else "one eighth")
        if scene=="schedule":b.dot(104+92*min(8,int(9*t)),352,10,ink)
        if scene in ("attempt","general"):T(270,425,"3 failures   +   1 success",26,ink,True)
        T(909,277,"…",36,grey)
    elif scene in ("restart","reset","solve"):
        T(480,128,"One cycle",30,ink,True)
        for i in range(3):
            x=195+i*202
            panel(b,x,233,106,78,"ABC"[i],*styles[i],38)
            arrow(b,x+55,233,x+148,233,grey)
            T(x+100,201,"Fail",23,grey)
            if i==0:
                arrow(b,x,274,x,351,blue)
                T(x,388,"Finish on A",27,blue,True)
            else:
                arrow(b,x,274,x,351,grey)
                T(x,388,"Finish on "+"ABC"[i],24,grey)
        panel(b,806,233,114,78,"?" if scene=="restart" else "A",pale,blue,38)
        if scene!="restart" and t>.2:
            T(808,333,"Restart",25,blue,True)
            T(808,387,"1/8",27,blue,True,on="one eighth" if scene=="reset" else None)
    elif scene in ("total","erase","report"):
        condition=scene in ("erase","report")
        T(480,142,"Report says A or C" if condition else "Delivery channel",31,ink,True)
        for j in range(7):
            x=180+100*j
            k=int(j>=4)+int(j>=6)
            dim=condition and k==1 and t>.41
            panel(b,x,237,87,91,"ABC"[k],*((light,grey) if dim else styles[k]),35)
            if dim:L([(x-44,265),(x+44,208)],grey,4)
        for i,(x,w,n) in enumerate(((330,380,4),(630,180,2),(780,80,1))):
            if condition and i==1:continue
            col=styles[i][1]
            L([(x-w/2,314),(x-w/2,333),(x+w/2,333),(x+w/2,314)],col,3)
            T(x,380,str(n)+"/7",31,col,True)
    else:raise ValueError(scene)
