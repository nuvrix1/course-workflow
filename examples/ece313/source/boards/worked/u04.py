def draw(b,scene,t):
    from math import exp, factorial
    from .graphics import (panel, bar, progress, arrow, dash, caption,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L=b.text,b.line
    if scene=="device":
        T(210,134,"One window",28,ink,True)
        for j in range(2):
            y=223+j*138
            T(196,y,("No flash","Flash")[j],31,blue if not j else teal,True)
            for k in range(1+3*j):
                x=323+265*progress(t,0,.76)+k*25
                b.dot(x,y,9,gold if k==0 else teal)
                L([(x-30,y),(x-14,y)],gold if k==0 else teal,4)
        panel(b,800,286,190,252,"Counter",light,ink,31)
        return
    if scene in ("ml","cross"):
        T(480,128,"Likelihood ratio",30,ink,True)
        for i in range(4):
            x=159+206*i
            T(x,195,"x = "+str(i),29,ink,True)
            if scene=="cross" or t>=i*.24:
                panel(b,x,278,167,92,str(4**i)+" / e³",pale,blue,32)
                if i<3:T(x+103,277,"→",30,grey)
            if scene=="cross" and t>i*.27:
                T(x,373,"< 1" if i<3 else "> 1",31,teal if i==3 else blue,True)
        return
    if scene in ("gap","compare"):
        T(172,136,"Threshold",27,ink,True)
        T(485,136,"False alarm",27,ink,True)
        T(787,136,"Detection",27,ink,True)
        for i,k in enumerate((3,4)):
            y=222+96*i
            T(173,y,k,35,ink,True)
            panel(b,485,y,232,78,("8.03%","1.90%")[i],peach if not i else mint,gold if not i else teal)
            T(787,y,("76.2%","56.7%")[i] if scene=="compare" else "?",32,ink,True)
        T(480,411,"False alarm limit    5%",30,ink,True)
        return
    # Keep the very same threshold across the prediction and the answer.
    k={"model":None,"budget":None,"raise":2+min(2,int(t*2.5)),"tails":4,"k3":3,
       "k3answer":3,"k4":3+int(t>.37),"choose":4,"miss":4,"detect":4}[scene]
    def graph(x,mean,label,mode):
        y=384
        step=32
        col=blue if mean==1 else teal
        T(x+141,126,label,27,col,True)
        L([(x-21,y),(x-21,188)],grey)
        for tick in (.2,.4):
            h=tick*490
            T(x-52,y-h,f"{tick:.1f}",21,grey)
            L([(x-25,y-h),(x-14,y-h)],grey)
        for i in range(10):
            h=490*exp(-mean)*mean**i/factorial(i)
            shade=(mode=="miss" and i<k or mode=="tail" and i>=k)
            bar(b,x+i*step,y,24,h,gold if shade else col)
            if scene=="choose" and k==5 and i==4 and t>.56:
                bar(b,x+i*step,y,24,h,peach,gold)
                arrow(b,x+i*step,y-h-71,x+i*step,y-h-6,gold)
            T(x+i*step,410,i,22,ink)
        L([(x-21,y),(x+313,y)])
        T(x+327,409,"…",24,grey)
        if k is not None and mode!="plain":
            cut=x+step*(k-.5)
            dash(b,cut,y,cut,183,ink,3)
            T(cut+38,167,"k = "+str(k),23,ink,True)
        if scene=="budget":T(x+151,178,"Mean   "+str(mean),25,ink)
    if scene in ("model","budget","raise","tails"):
        mode="plain" if k is None else "tail"
        graph(94,1,"No flash",mode)
        graph(553,4,"Flash",mode)
    elif scene=="choose":
        graph(94,4,"Flash","tail")
        if t>.1:
            k=5
            graph(553,4,"Flash","tail")
    elif scene in ("k3","k3answer","k4","miss","detect"):
        flash=scene in ("miss","detect")
        graph(127,4 if flash else 1,"Flash" if flash else "No flash","miss" if scene=="miss" else "plain" if scene=="k3" else "tail")
        if scene=="k3":
            T(223,274,"?",32,gold,True)
            arrow(b,223,302,223,344,gold)
        caption(b,704,179,{"k3":["False alarms",("Subtract which counts?",ink)],
              "k3answer":["False alarms",("X ≥ 3",gold),("Limit   5%",ink)],
              "k4":["False alarms",("X ≥ "+str(k),gold),("Limit   5%",ink)],
              "miss":["Miss",("X ≤ 3",gold),("Mean   4",teal)],
              "detect":["Detection",("X ≥ 4",gold),("Mean   4",teal)]}[scene],360)
    else:raise ValueError(scene)
