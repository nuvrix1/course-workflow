def draw(b,scene,t):
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("route","journey","extra","estimate","predict","last"):
        if scene in ("route","journey"):
            T(255,130,"Transfers",27,ink,True)
            T(622,130,"Route" if scene=="route" else "Travel time (min)",27,ink,True)
            for j in range(3):
                y=206+93*j
                panel(b,255,y,148,67,j,pale,blue)
                if scene=="route":
                    L([(421,y),(824,y)],blue,5)
                    for k in range(j+2):
                        x=421+k*403/(j+1)
                        D(x,y,16,teal if 0<k<j+1 else blue)
                        D(x,y,9,"white")
                else:
                    for k,m in enumerate([6,9,18][j]+a for a in (-2,2)):
                        panel(b,509+219*k,y,158,67,m,mint,teal)
            return
        if scene=="last":
            T(480,125,"Mean squared error (min²)",28,ink,True)
            for j,(lbl,v,col) in enumerate([("Constant",30,grey),("Line",6,blue),("By route",4,teal)]):
                y=194+j*94
                T(174,y,lbl,28,col,True)
                b.rect(296,y-26,16*v,52,col)
                T(335+16*v,y,v,28,col,True)
            return
        values={"extra":[("Store 3 values","One per count"),("Store a line","Same increment")],
                "estimate":[("Sample","Estimate a parameter"),("Mean squared error","Variance and bias")],
                "predict":[("No count","Constant"),("Known count","Line or table")]}[scene]
        for j,(a,z) in enumerate(values):
            y=180+j*164
            panel(b,249,y,379,105,a,pale,blue,28)
            arrow(b,451,y,513,y)
            panel(b,716,y,385,105,z,mint,teal,28)
        return
    if scene in ("means","one","line","slope","values","compare"):
        x,y,w,h=153,396,358,250
        X=lambda i:x+45+129*i
        Y=lambda v:y-v*12
        axes(b,x,y,w,h,"X","Y",[(45+129*i,i) for i in range(3)],[(12*v,v) for v in (5,10,15,20)])
        if scene=="one":
            L([(x,Y(11)),(x+w,Y(11))],gold,4)
        if scene=="line":
            D(X(1),Y(11),10,gold)
        if scene in ("values","compare"):
            L([(X(i),Y(5+6*i)) for i in (-.25,2.28)],gold,4)
        for i,m in enumerate([6,9,18]):
            for v in (m-2,m+2):
                D(X(i),Y(v),9,blue)
            D(X(i),Y(m),9,teal)
            if scene=="compare":
                L([(X(i),Y(m)),(X(i),Y(5+6*i))],gold,4)
                D(X(i),Y(5+6*i),6,gold)
                D(X(i),Y(m),6,teal)
            if scene in ("one","slope"):
                dash(b,X(i)-14,Y(m),X(i)-14,Y(11),gold,3,4)
        caption(b,735,142,{"means":["Times in minutes",("Pairs",blue),("Midpoints",teal)],
            "one":["No observation",("Constant 11",gold,"eleven"),("Means   6, 9, 18",teal)],
            "line":["Through (1, 11)",("Slope?",gold)],
            "slope":["Centered counts",("−1, 0, 1",blue),("Mean shifts",ink),("−5, −2, 7",teal)],
            "values":["Transfer counts",("0, 1, 2",blue),("Straight line",gold),("Means   6, 9, 18",teal)],
            "compare":["Minutes",("Line   5, 11, 17",gold),("Means   6, 9, 18",teal),("Gaps   −1, 2, −1",ink)]}[scene],340)
        return
    if scene in ("bus","groups","best","weight","without","why","loss","total","continuous"):
        if scene=="continuous":
            x,y=114,385
            axes(b,x,y,410,220,"x","")
            b.d.polygon([(x,y),(x+414,y),(x+414,y-226)],pale)
            for i in range(6):
                j=47+i*68
                c=gold if i==3 else teal
                L([(x+j,y),(x+j,y-.546*j)],c,7)
                D(x+j,y-.273*j,8,c)
            caption(b,738,155,["Each slice",("Conditional variance",teal),("Weight by fₓ(x)",gold)],323)
            return
        for i,(day,col,bg) in enumerate([("Weekday",blue,pale),("Weekend",teal,mint)]):
            y=194+i*144
            panel(b,188,y,251,90,day,bg,col,29)
            T(397,y,("5/7","2/7")[i],30,col,True)
            if scene=="bus":
                for j in range(5 if i==0 else 2):
                    b.rect(506+j*76,y-31,65,62,bg,col)
            else:
                T(590,y,(3,10)[i],30,col,True)
                if scene in ("why","loss"):
                    T(792,y,("−2","+5")[i],30,gold,True)
                else:T(792,y,(4,9)[i],30,col,True)
        if scene!="bus":
            for j,(v,c) in enumerate([(397,"Weight"),(590,"Mean"),(792,"Mean − 5" if scene in ("why","loss") else "Variance")]):T(v,118,c,24,ink,True)
        if scene=="weight":T(480,424,"Average the variances",25,ink,True)
        elif scene=="without":T(480,424,"Average the means",25,ink,True)
        elif scene=="total":T(480,424,"Within   38/7      +      Between   10",25,ink,True)
        return
    if scene not in ("family","shift","center","expand","mixed","zero","tilt","penalty"):raise ValueError(scene)
    if scene in ("zero","penalty"):
        x,y=137,395
        axes(b,x,y,386,219,"a","MSE",[(193,"a*")])
        X=lambda v:x+193+119*v
        Y=lambda v:y-53-74*v**2
        L([(X(j/100),Y(j/100)) for j in range(-155,156)],blue,5)
        dash(b,X(0),y,X(0),Y(0),teal,3)
        D(X(0),Y(0),8,teal)
        if scene=="penalty":
            d=1.25*progress(t,.04,.8)
            D(X(d),Y(d),9,gold)
            dash(b,X(d),Y(d),X(d),Y(0),gold,3)
            dash(b,X(0),Y(0),X(d),Y(0),grey,3)
            T(403,372,"d",24,gold,True)
        caption(b,739,170,["Positive curvature",("Minimum",teal)] if scene=="zero" else ["Change in slope",("Extra cost",gold)],341)
        return
    x,y=154,390
    cx,cy=357,263
    coords=[(-170,-54),(-102,-89),(-34,26),(34,-26),(102,89),(170,54)]
    s=sum(j*k for j,k in coords)/sum(j*j for j,k in coords)
    if scene in ("family","shift"):
        axes(b,x,y,408,238,"X","Y")
    else:
        arrow(b,135,cy,567,cy,grey)
        arrow(b,cx,418,cx,108,grey)
        T(590,cy,"U",24,ink,True)
        T(cx+26,116,"V",24,ink,True)
    off=(31-51*progress(t) if scene=="family" else -40*(1-progress(t)) if scene=="shift" else 0)
    if scene in ("family","shift","tilt"):
        L([(cx+i,cy-s*i+off) for i in [-189,189]],teal,4)
    for u,v in coords:
        if scene=="tilt":L([(cx+u,cy-v),(cx+u,cy-u*s)],gold,3)
        D(cx+u,cy-v,10,blue)
    if scene!="family":D(cx,cy,10,gold)
    caption(b,767,155,{"family":["Slope fixed",("Intercept?",teal)],
            "shift":["Pass through",("Both means",gold)],
            "center":["Subtract means",("Input U",blue),("Target V",blue)],
            "expand":["Squared error",("(V − aU)²",teal)],
            "mixed":["Average product",("E[UV]",blue)],
            "tilt":["Residual V − a*U",("No linear trend",gold)]}[scene],279)
