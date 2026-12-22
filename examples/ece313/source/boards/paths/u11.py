def draw(b,scene,t):
    from math import comb, exp
    from worked.graphics import (axes, progress, arrow, dash, panel, caption, bar,
                                 ink, blue, pale, teal, mint, gold, peach, light, grey)
    T,L,D=b.text,b.line,b.dot
    if scene in ("setup","spread","promise","cancel","law","reference","correct","gain","finish"):
        if scene in ("reference","correct","gain","finish"):
            rows=[("Average error","B","Mean noise"),("Reference error","B","Noise Z")]
            if scene=="gain":
                rows=[("Offset left","B/2","−Z/2"),("Fresh term","Mean noise","")]
            for j,(name,a,z) in enumerate(rows):
                y=182+j*133
                T(205,y,name,27,ink,True,295)
                panel(b,486,y,211,82,a,pale,blue,28)
                if z:
                    T(630,y,"+",30,ink,True)
                    panel(b,786,y,231,82,z,mint,teal,27)
            if scene=="gain":T(480,417,"Two independent errors",26,blue,True)
            elif scene=="correct":T(480,417,"Predict B from R",28,ink,True)
            elif scene=="finish":T(480,417,"One shared source of error",27,blue,True)
            else:T(480,417,"Reference error R",26,ink,True)
            return
        if scene=="promise":
            T(480,147,"Average error in millimeters",27,ink,True)
            b.rect(278,214,404,79,mint,teal)
            b.rect(114,214,164,79,peach,gold)
            b.rect(682,214,164,79,peach,gold)
            T(480,253,"Within tolerance",27,teal,True)
            for j in (-2,0,2):T(480+j*101,327,str(j).replace("-","−"),26,ink,True)
            T(480,415,"Can either tail be made arbitrarily small?",26,ink,True)
            return
        for j,label in enumerate(["Reading","Shared offset","Fresh error"]):
            T(214+267*j,125,label,26,ink,True)
        for j in range(3):
            y=196+j*81
            src=("X₁","X₂","X₃")[j]
            T(214,y,src+" − θ",29,ink,True)
            panel(b,481,y,190,65,"B",pale,blue,29)
            panel(b,748,y,190,65,("E₁","E₂","E₃")[j],mint,teal,29)
            T(345,y,"=",29,ink)
            T(615,y,"+",29,ink)
        if scene=="spread":
            T(481,429,"SD   1 mm",24,blue,True)
            T(748,429,"SD   2 mm",24,teal,True)
        if scene in ("cancel","law"):
            T(481,429,"Variance   1",24,blue,True)
            T(748,429,"Variance   4/n",24,teal,True)
        return
    if scene in ("count","plan","survey","bound","safe","solve","take"):
        if scene=="survey":
            for i in range(10):
                panel(b,157+72*i,229,65,66,("Yes","No","Yes","Yes","No","No","No","Yes","No","Yes")[i],
                      mint if i in (0,2,3,7,9) else light,teal if i in (0,2,3,7,9) else grey,21)
            T(480,136,"One sample",29,ink,True)
            T(480,343,"Margin   ±0.05      Coverage   90%",28,ink,True)
            return
        rows={"count":[("Plan","Number of responses"),("Predict","Joint Gaussian pair")],
            "plan":[("More readings","Fresh errors"),("Reference","Shared offset")],
            "bound":[("Coverage","At least 90%"),("Miss","At most 10%")],
            "safe":[("Margin","0.05"),("Chebyshev","Bound ≤ 0.1")],
            "solve":[("Largest SE","1 / (2√n)"),("Margin","0.05")],
            "take":[("Plan","90%"),("At p = 0.49","89.92%")]}[scene]
        for i,(a,z) in enumerate(rows):
            y=182+i*153
            panel(b,229,y,342,97,a,pale,blue,28)
            arrow(b,410,y,494,y)
            panel(b,703,y,403,97,z,mint if scene!="take" or not i else peach,
                  teal if scene!="take" or not i else gold,27)
        return
    if scene=="variance":
        x,y,w=142,387,421
        axes(b,x,y,w,217,"p","",[(0,0),(w/2,"1/2"),(w,1)],[(207,"1/4")])
        L([(x+w*k/160,y-828*(k/160)*(1-k/160)) for k in range(161)],blue,5)
        dash(b,x+w/2,y,x+w/2,y-207,gold,3)
        D(x+w/2,y-207,9,gold)
        T(x+140,122,"p(1 − p)",28,ink,True)
        caption(b,743,182,["Largest variance",("p = 1/2",gold)],286)
        return
    if scene in ("normal","four","many"):
        wide=scene=="normal"
        spread=1 if wide else 2**.5 if scene=="four" else (1+3*(1-progress(t)))**.5
        edge=1.64485 if wide else 2
        x,y,f=349,386,70
        X=lambda v:x+v*f
        Y=lambda v:y-220/spread*exp(-.5*(v/spread)**2)
        for j in range(-358,359):
            v=j/100
            L([(X(v),y),(X(v),Y(v))],pale if abs(v)<edge else gold,2)
        L([(X(j/100),Y(j/100)) for j in range(-358,359)],blue,4)
        arrow(b,78,y,616,y)
        for v in [-edge,edge]:
            dash(b,X(v),y,X(v),215,gold,3)
            T(X(v),416,("−a" if v<0 else "a") if wide else ("−2" if v<0 else "2"),25,gold,True)
        T(x,416,0,25,ink)
        T(x,120,"Standard normal" if wide else "Average error (mm)",26,ink,True)
        caption(b,765,168,{"normal":["Two tails",("5% each",gold)],
            "four":["4 readings",("SD   √2",blue,"square root of two"),("Two tails",gold,"missing on either")],
            "many":["Large sample",("SD tends to 1",blue,"tends to one"),("Two tails",gold)]}[scene],287)
        return
    if scene in ("integer","multiply","exact"):
        if scene=="multiply":
            T(480,125,"Number of yes responses",27,ink,True)
            for start,base,edge,name in [(103,118,119.24,"Lower end"),(536,145,146.34,"Upper end")]:
                T(start+160,193,name,26,ink,True)
                edge_x=start+95*(edge-base)
                left,right=(edge_x,start+312) if base==118 else (start-25,edge_x)
                b.rect(left,270,right-left,58,mint)
                L([(start-25,300),(start+312,300)],ink,3)
                dash(b,edge_x,239,edge_x,342,gold,3)
                for i in range(4):
                    x=start+95*i
                    D(x,300,10,ink)
                    T(x,369,base+i,24,ink,True)
        elif scene=="integer":
            T(480,133,"True proportion   0.49",29,ink,True)
            b.rect(225,218,510,79,mint,teal)
            axes(b,132,316,696,0,"","",[(93,.44),(348,.49),(603,.54)])
            T(480,257,"X / 271",29,teal,True)
            T(480,414,"Which counts?",27,ink,True)
        else:
            x,y=481,384
            X=lambda k:x+(k-133)*10
            for k in range(96,171):
                prob=comb(271,k)*.49**k*.51**(271-k)
                bar(b,X(k),y,9,4180*prob,teal if 120<=k<=146 and k<=120+26*t else gold)
            L([(94,y),(869,y)],ink)
            for i in (120,146):
                T(X(i),y+27,i,24,ink,True)
                dash(b,X(i),y-71,X(i),163,grey,3)
            T(x,124,"Qualifying counts",28,ink,True)
        return
    if scene in ("channels","linear","product","cross"):
        for i,(eq,col,bg) in enumerate([("A + 2B",blue,pale),("3A − cB",teal,mint)]):
            y=191+i*147
            panel(b,190,y,189,82,("A","B")[i],bg,col,32)
            arrow(b,284,y,510,y,col)
            arrow(b,284,y,510,529-y,col)
            panel(b,683,y,315,91,eq,bg,col,32)
        T(185,114,"Independent",25,ink,True)
        T(685,114,"Channels U and V",25,ink,True)
        if scene in ("product","cross"):T(480,426,"E[AB] = 0" if scene=="cross" else "E[UV] = ?",26,ink,True)
        return
    if scene in ("function","forward","back","pitfall"):
        T(480,123,"Only the second output changes",27,ink,True)
        for i in range(2):
            y=207+i*143
            col,bg=(teal,mint) if i else (blue,pale)
            panel(b,211,y,209,81,"V" if i else "U",bg,col,34)
            panel(b,748,y,209,81,"V³" if i else "U",bg,col,34)
            rev=scene=="back"
            arrow(b,637 if rev else 319,y,319 if rev else 637,y,col,4)
            T(480,y-31,"Unchanged" if not i else "Cube root" if rev else "Cube",23,col,True)
        if scene=="pitfall":T(480,426,"Joint Gaussian test on U and V",24,ink,True)
        return
    raise ValueError(scene)
