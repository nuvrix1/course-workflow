def draw(b,scene,t):
    from math import exp,sqrt
    from .graphics import (panel, bar, progress, arrow, dash, caption, axes,
                           blue, teal, gold, ink, grey, pale, mint, peach, light)
    T,L,D=b.text,b.line,b.dot
    if scene in ("voltage","model","ask"):
        panel(b,226,170,256,89,"Voltage Y",pale,blue)
        panel(b,226,333,256,89,"Noise W",light,ink)
        arrow(b,356,170,447,237)
        arrow(b,356,333,447,266)
        panel(b,491,252,83,83,"+",light,ink,39)
        arrow(b,535,252,624,252)
        panel(b,756,252,254,89,"X = 5 V",mint,teal,32)
        if scene=="model":
            T(228,246,"N(1, 4)",26,blue,True)
            T(228,414,"N(0, 4)",26,grey,True)
        elif scene=="voltage":
            T(742,376,"Power   Y²",30,ink,True)
        else:T(732,376,"Square the estimate?",28,ink,True,353)
        return
    if scene in ("center","gain","reading","residual","independent"):
        x,y,s=157,379,52
        pt=lambda a,v:(x+s*a,y-s*v)
        axes(b,x,y,6*s,4.5*s,"x","y",[(s,1),(5*s,5)],[(s,1),(3*s,3)])
        if scene!="center":
            L([pt(0,.5),pt(6,3.5)],blue,6)
        dash(b,*pt(1,0),*pt(1,1),grey)
        dash(b,*pt(0,1),*pt(1,1),grey)
        D(*pt(1,1),8,ink)
        if scene in ("reading","residual","independent"):
            dash(b,*pt(5,0),*pt(5,3),grey)
            dash(b,*pt(0,3),*pt(5,3),teal)
            D(*pt(5,3),8,teal)
            if scene!="reading":
                arrow(b,*pt(5,3.2),*pt(5,4.62),gold,4)
                T(*pt(5.52,4.1),"R",27,gold,True)
                D(*pt(5,4.62),7,gold)
        caption(b,723,177,{"center":["At the means",("x = 1, y = 1",ink)],
          "gain":["Conditional mean",("Covariance / variance",blue)],
          "reading":["Reading   5 V",("Predicted voltage",teal)],
          "residual":["Residual",("True − predicted",gold)],
          "independent":["Jointly Gaussian",("Cov(R, X) = 0",blue),("Independent",teal)]}[scene])
        return
    if scene in ("variance","average","confirm","answer"):
        power=scene!="variance"
        a,d=(9,2) if scene=="answer" else (3,2) if scene=="average" else (1,4) if power else (2,2)
        width=675/(a+d)
        xa=141
        xb=xa+a*width
        T(480,137,"Average power (W)" if scene in ("average","confirm") else
          "Power estimate (W)" if power else "Voltage variance (V²)",31,ink,True)
        for i,(value,x,col) in enumerate(((a,xa,blue),(d,xb,teal))):
            if i and t<.32:continue
            b.rect(x,210,value*width,94,col)
            markers={"variance":("or two","!other two"),
                    "answer":("nine","variance of two"),
                    "average":("is three","add the residual"),
                    "confirm":("mean one","variance four")}
            T(x+value*width/2,257,value,39,"white",True,on=markers[scene][i])
        below={"answer":("Prediction squared","Residual variance"),
               "average":("Mean square of predictions","Residual variance"),
               "confirm":("Mean squared","Variance"),
               "variance":("Prediction variance","Residual variance")}[scene]
        for j,v in enumerate(below):
            D(295,359+j*51,11,(blue,teal)[j])
            T(526,359+j*51,v,27,ink,True,412)
        return
    if scene not in ("distribution","power","tail","scale"):raise ValueError(scene)
    def pt(v,d=0):return 313+54*(v-3),384-216*d
    def pdf(v):return pt(v,exp(-((v-3)**2)/4))
    if scene=="scale":
        points=[pt(5)]+[pdf(v/20) for v in range(100,151)]+[pt(7.5)]
        if t>.31:b.d.polygon(points,peach)
    L([pt(-1.5),pt(7.5)])
    L([pdf(v/20) for v in range(-30,151)],blue,6)
    for v in (1,3,5):
        L([pt(v,-.03),pt(v,.03)])
        T(313+(v-3)*54,411,v,26,ink)
    dash(b,*pt(3),*pdf(3),teal,3)
    T(313,125,"True voltage given X = 5",27,ink,True,444)
    if scene in ("tail","scale"):
        dash(b,*pt(5),*pt(5,.85),gold,3)
        T(*pt(5,.95),"5 V",25,gold,True)
    caption(b,748,180,{"distribution":["Conditional law",("Mean   3",teal),("Variance   2",blue)],
              "power":["Second moment",("Mean squared",teal),("+ variance",blue)],
              "tail":["Above 5 V",("Half the area?",ink)],
              "scale":["Above 5 V",("z = √2",gold,"number of standard"),("Upper tail",gold)]}[scene],328)
