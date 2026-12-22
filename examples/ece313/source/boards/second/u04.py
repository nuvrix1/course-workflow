def draw(b,scene,t):
    from worked.graphics import blue, teal, ink, gold, pale, grey, peach, mint, light, progress, panel, dash, arrow
    T,L,D=b.text,b.line,b.dot
    if scene=="network":
        panel(b,200,222,250,102,"Device",pale,blue)
        panel(b,760,222,250,102,"Connection",mint,teal)
        arrow(b,329,222,625,222,ink,4)
        D(334+273*progress(t),222,10,gold)
        T(480,360,"One independent try per second",28,ink,True)
        return
    if scene in ("log","events","last","product","collect","logarithm","derivative","future","none"):
        if scene in ("log","events","last","product"):
            for i,row in enumerate(["FS","FFS","FFF"]):
                y=174+94*i
                T(174,y,"Test "+str(i+1),26,ink,True)
                for j,ch in enumerate(row):
                    if scene=="log" and progress(t)<(i*3+j+1)/9:continue
                    panel(b,316+99*j,y,92,70,ch,mint if ch=="S" else peach,teal if ch=="S" else gold)
                if scene!="log" or t>=1:
                    T(693,y,"Connected" if i!=2 else "Stopped watching",23,teal if i!=2 else grey,True)
            T(316,112,1,22)
            T(415,112,2,22)
            T(514,112,3,22)
        else:
            for j in range(8):
                success=scene!="none" and j in (1,4)
                panel(b,140+97*j,222,90,74,"S" if success else "F",mint if success else peach,teal if success else gold)
            if scene=="future":
                arrow(b,480,277,480,323)
                for j in range(2):panel(b,430+100*j,376,90,69,"F",peach,gold)
            elif scene!="none":
                T(480,355,"2 successes     6 failures",28,ink,True)
            else:
                T(480,355,"8 failures",28,ink,True)
        return
    x=lambda p:164+p*648
    y=lambda value:362-232*value
    arrow(b,139,362,851,362)
    arrow(b,164,388,164,93)
    for p in (0,1):
        T(x(p),400,p,26)
    T(856,392,"p",28,ink,True)
    boundary=scene=="boundary"
    T(84,148,"L(p)" if boundary else "Relative",24,ink,True)
    if not boundary:T(84,183,"likelihood",23,ink,True)
    def curve(a,m,col):
        hi=a/(a+m)
        normalize=hi**a*(1-hi)**m
        values=[]
        for j in range(301):
            p=j/300
            values.append((x(p),y(p**a*(1-p)**m/normalize)))
        L(values,col,5)
    if boundary:
        curve(0,8,blue)
        D(x(0),y(1),10,blue)
        D(x(0),y(1),5,"white")
        T(130,128,"1",26)
        D(x(1),362,8,blue)
        D(x(1),362,4,"white")
        return
    curve(2,6,blue)
    if scene=="solve":return
    dash(b,x(.25),y(1),x(.25),362,teal,3)
    T(x(.25),394,"1/4",24,teal,True,on="!one quarter" if scene=="sign" else None)
    if scene=="sign":
        arrow(b,194,216,288,136,teal,4)
        arrow(b,409,136,506,230,gold,4)
        T(241,139,"+",25,teal,True,on="positive to the right")
        T(491,144,"−",25,gold,True,on="negative")
    if scene=="compare":
        curve(2,3,gold)
        dash(b,x(.4),y(1),x(.4),362,gold,3)
        T(x(.4),394,"2/5",24,gold,True,on="!two fifths")
        T(676,132,"All three tests",24,blue,True)
        T(676,180,"First two only",24,gold,True)
