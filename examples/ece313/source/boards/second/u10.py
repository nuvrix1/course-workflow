def draw(b,scene,t):
    from worked.graphics import (blue, teal, ink, gold, pale, grey, peach, mint, light,
                               progress, panel, dash, arrow)
    T,L,D=b.text,b.line,b.dot
    if scene in ("meter","population","known","all","unknown","agreement","mixed"):
        x=lambda v:480+124*(v-10)
        arrow(b,115,261,856,261)
        for v in range(8,13):
            L([(x(v),255),(x(v),273)])
            T(x(v),301,v,25)
        T(864,295,"g",23,ink)
        if scene in ("meter","population","known","all"):
            for z in (8,12):
                panel(b,x(z),172,149,60,"1/2",pale,blue)
                D(x(z),261,9,blue)
            dash(b,480,156,480,261,gold,4)
            T(480,123,"True mean",26,gold,True)
            if scene in ("population","known","all"):
                for z,sign in [(8,"−2"),(12,"+2")]:
                    a=x(z)
                    arrow(b,475 if z==8 else 485,370,a,370,gold)
                    T((a+480)/2,404,sign,25,gold,True)
        else:
            mix=scene=="mixed"
            for z,y in [(8,177),(12 if mix else 8,222)]:
                D(x(z),y,16,blue)
                D(x(z),y,9,pale)
            center=10 if mix else 10-2*progress(t) if scene=="agreement" else None
            if center:
                arrow(b,x(center),375,x(center),323,gold,4)
                T(x(center),407,"Sample mean",26,gold,True)
            else:
                T(480,393,"Sample mean?",28,ink,True)
        return
    if scene in ("general","n"):
        labels=["Known mean","Fitted mean"]
        for j,label in enumerate(labels):
            x=264+432*j
            T(x,139,label,29,ink,True)
            for k,pos in enumerate([-126,-45,86,142]):
                D(x+pos,278,13,blue)
            L([(x-172,306),(x+172,306)],ink,4)
            pos=x-53 if not j else x+14
            arrow(b,pos,198,pos,253,gold,4)
            T(pos,331,"μ" if not j else "x̄",29,gold,True)
            if scene=="general":T(x,409,"Divisor?",24,grey,True)
        return
    # Keep the four pairs in the same columns when changing the denominator.
    for j,(label,sample) in enumerate(zip(["8, 8","8, 12","12, 8","12, 12"],[0,4,4,0])):
        x=338+149*j
        panel(b,x,144,145,62,label,pale,blue,26)
        val=sample if scene!="rows" or t>(j+.4)/4 else "?"
        panel(b,x,212,145,62,str(val),light,ink,26)
        if scene in ("cost","loss"):
            panel(b,x,280,145,62,str(2*sample),mint,teal,26)
    for i,label in enumerate(["Pair","Divide by 2","Divide by 1"]):
        if i==2 and scene not in ("cost","loss"):break
        T(142,144+68*i,label,23,[blue,ink,teal][i],True,224)
    if scene in ("cost","loss"):
        T(561,380,"True variance  =  4",27,gold,True)
