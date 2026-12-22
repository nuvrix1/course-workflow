def draw(b,scene,t):
    from .graphics import (panel, bar, progress, arrow, dash, caption,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line
    if scene in ("meter","limit","expect","reason"):
        for i in range(2):
            y=185+142*i
            panel(b,193,y,236,96,"0   1   2",pale,blue,36)
            T(193,y-72,"Counter "+"IJ"[i],25,ink,True)
            arrow(b,313,y,423,245+22*i,blue)
        panel(b,475,256,98,98,"+",light,ink,50)
        T(475,170,"Sum",28,ink,True)
        arrow(b,526,256,658,256)
        if scene in ("meter","limit"):
            x=min(4,int(5*t))
            T(590,218,x,38,blue,True)
            out=str(min(2,x))
        else:
            T(590,218,"0–4",30,blue,True)
            out="0  1  2"
        T(780,152,"Display",28,ink,True)
        panel(b,780,256,226,138,out,mint,teal,46)
        T(780,367,"Limit   2",28,gold,True)
        if scene=="expect":
            T(481,398,"Mean sum   2",29,ink,True)
        if scene=="reason":
            T(456,398,"0 and 1 lower the average",27,ink,True)
        return
    def table(x,y):
        loss=scene in ("loss","subtract")
        T(x+96,y-108,"Counter J",26,ink,True)
        T(x-102,y+86,"I",29,ink,True)
        for i in range(3):
            T(x-57,y+i*84,i,27,blue,True)
            T(x+96*i,y-61,i,27,blue,True)
            for j in range(3):
                xx=x+96*j
                yy=y+84*i
                raw=i+j
                capped = scene in ("pmf","conclusion") or (scene=="merge" and t>=(i*3+j)*.11)
                shaded=(raw>=2 and capped) or (raw>2 and loss)
                shown=(min(raw,2) if capped else raw)
                if scene=="subtract": shown=max(0,raw-2)
                if scene=="grid":
                    shown="1/9"
                elif scene=="sum" and t<.1*(i*3+j): shown=""
                hot = (peach,gold) if loss else (mint,teal)
                b.rect(xx-42,yy-37,84,74,hot[0] if shaded else pale)
                T(xx,yy,shown,34,hot[1] if shaded else ink,True,
                  on="!one ninth" if scene=="grid" else None)
    def pmf(x,y):
        L([(x-57,y),(x+284,y)])
        for i,c in enumerate([1,2,6]):
            xx=x+108*i
            h=c*32*progress(t,0,.85) if scene=="pmf" else c*32
            bar(b,xx,y,76,h,teal if i==2 else blue)
            T(xx,y+30,i,27,ink,True)
            if scene!="pmf" or t>.76:
                T(xx,y-h-26,f"{c}/9",27,ink,True,
                  on=("one ninth","two ninths","!six ninths")[i] if scene=="pmf" else None)
        T(x+108,124,"Display probability",27,ink,True)
    if scene in ("grid","sum","merge","pmf","loss","subtract","conclusion"):
        table(190,220)
        if scene in ("pmf","conclusion"):
            pmf(605,387)
        else:
            lines={"grid":["Input pairs",("9 equal masses",blue)],
                   "sum":["Sum",("X = I + J",blue)],
                   "merge":["Displayed value",("Y = min(X, 2)",teal)],
                   "loss":["True sum",("X > 2",gold)],
                   "subtract":["Counts lost",("X − Y",gold),("1 + 1 + 2",gold)]}
            caption(b,694,207,lines[scene])
    elif scene in ("mean","square","variance","units"):
        pmf(174,387)
        if scene in ("mean","square"):
            square=scene=="square"
            T(697,124,"Second moment" if square else "Mean",28,ink,True)
            for i,c in enumerate((1,2,6)):
                if t<i*.3: continue
                val=i*i if square else i
                term=("six times four" if i==2 else "square each") if square else (
                    "zero contributes","one contributes","two contributes")[i]
                T(690,204+i*80,f"{val} × {c}/9  =  {val*c}/9",31,teal if i==2 else ink,True,on=term)
        elif scene=="variance":
            caption(b,703,190,["Subtract",("Second moment",blue),("− (mean)²",teal)])
        else:
            caption(b,703,192,["Spread",("Variance   38/81",blue),("Take the square root",teal)],362)
    else:raise ValueError(scene)
