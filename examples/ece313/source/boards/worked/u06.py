def draw(b,scene,t):
    from math import exp,factorial
    from .graphics import (panel, bar, progress, arrow, dash, caption,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line
    if scene in ("counter","deadline","paths","age","event","changed","empty","range"):
        title={"counter":"Report after three requests","deadline":"Still waiting at six seconds?",
               "paths":"No report by two seconds","age":"Start over?",
               "event":"At most two requests so far",
               "changed":"What if the relay was empty?",
               "empty":"Wait for three new requests","range":"Wait for just one more"}[scene]
        T(480,132,title,30,ink,True)
        if scene=="counter":
            for i in range(3):
                panel(b,193+146*i,274,108,102,str(i+1),mint if t>i*.29 else light,teal if t>i*.29 else grey,33)
            arrow(b,555,274,650,274)
            panel(b,757,274,201,95,"Report",pale if t>.8 else light,blue if t>.8 else grey)
            T(329,393,"Rate    0.5 per second",26,ink,True)
            return
        selected=[0] if scene in ("changed","empty") else [2] if scene=="range" else [0,1,2]
        T(203,198,"First 2 s",26,ink,True)
        T(606,198,"Next 4 s",26,ink,True)
        for i in selected:
            y=320+((i-1)*68 if len(selected)>1 else 0)
            x=340
            L([(82,y),(880,y)],grey,3)
            for dx in (82,340,858): L([(dx,y-10),(dx,y+10)],ink,3)
            if scene not in ("deadline","age") or i:
                for j in range(i):
                    b.dot(154+102*j,y,12,blue)
            if scene in ("empty","range"):
                T(590,262,"Need "+str(3-i)+" more",26,teal,True)
            if scene in ("age","deadline"):T(606,y-17,"?",29,gold,True)
        for x,val in [(82,0),(340,2),(858,6)]:T(x,429,val,26,ink)
        dash(b,340,226,340,406,teal)
        return
    if scene in ("nested","divide"):
        T(480,129,"Which waits survive?",29,ink,True)
        T(205,208,"T > 2",32,blue,True)
        T(205,326,"T > 6",32,teal,True)
        for j,l in enumerate([2.5/exp(1),8.5/exp(3)]):
            y=208+118*j
            b.rect(335,y-34,516,68,light)
            b.rect(335,y-34,l*516,68,(blue,teal)[j])
            if scene=="divide":
                T(424,y,f"{l:.4f}",27,"white",True)
        dash(b,335+8.5/exp(3)*516,254,335+8.5/exp(3)*516,365,ink)
        T(340,406,"0",23,ink)
        T(851,406,"1",23,ink)
        return
    if scene in ("two","six","result","mean"):
        rate={"two":1,"six":3,"result":2,"mean":1.5}[scene]
        T(258,135,"Count probabilities",28,ink,True)
        L([(84,389),(458,389)])
        for i in range(8):
            x=111+i*44
            h=480*exp(-rate)*rate**i/factorial(i)
            bar(b,x,389,36,h*progress(t,0,.7) if scene!="mean" else h,
                teal if i<3 else light,teal if i<3 else grey)
            T(x,417,i,24)
        T(469,412,"…",24)
        caption(b,689,181,
            ["Poisson count",("0, 1 or 2",teal),("Mean   t / 2",blue)] if scene=="mean" else
            [str(rate*2)+" seconds",("Mean   "+str(rate),blue),("0, 1 or 2",teal)])
        return
    if scene!="compare":raise ValueError(scene)
    T(243,132,"Count at 2 s",29,ink,True)
    T(668,132,"Chance of waiting past 6 s",28,ink,True,415)
    for j,(label,num) in enumerate((("Two",1),("Unknown, below 3",3.4),("None",5))):
        y=211+82*j
        T(240,y,label,28,ink,True)
        width=461*num/exp(2)
        b.rect(402,y-23,width,46,teal if j==1 else pale,teal if j==1 else blue)
        T(474+width,y,f"{num/exp(2):.1%}",26,ink,True)
