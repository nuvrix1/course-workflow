def draw(b,scene,t):
    from worked.graphics import blue, teal, ink, gold, pale, grey, peach, mint, light, progress, panel, dash, arrow
    T,L,D=b.text,b.line,b.dot
    colors=[blue,teal,gold]
    weights=["a","b","r"]
    counts=[0,2,5]
    if scene in ("packs","goal","two","solve","low"):
        for i,x in enumerate((211,480,749)):
            b.d.rounded_rectangle((x-105,138,x+105,280),18,fill=light,outline=colors[i],width=3)
            for j in range(counts[i]):
                xx=x-56+56*(j%3) if i==2 else x-34+68*j
                yy=178+57*(j//3) if i==2 else 209
                D(xx if j<3 else xx+28,yy,18,colors[i])
            T(x,319,["0 seeds","2 seeds","5 seeds"][i],28,colors[i],True)
            if scene!="packs":
                panel(b,x,393,135,55,weights[i],[pale,mint,peach][i],colors[i])
        return
    if scene in ("limits","target"):
        # Number line of permitted variances. Mark the two requests separately.
        X=lambda s:140+s*99
        arrow(b,98,262,871,262)
        T(480,109,"Mean = 3",29,ink,True)
        for i in range(8):
            x=X(i)
            L([(x,252),(x,272)])
            T(x,300,str(i),24,ink,True)
        if scene=="target":t=1
        if t>0:
            L([(X(2),262),(X(2+4*progress(t,0,.54)),262)],teal,12)
            D(X(2),262,11,teal)
            if t>=.54:D(X(6),262,11,teal)
        for z,c,a in [(1,gold,.67),(3,blue,.92)]:
            if t>a:
                arrow(b,X(z),184,X(z),240,c)
                T(X(z),155,z,26,c,True)
        T(480,370,"Variance",28)
        return
    def pmf(r):return [(3*r-1)/2,(3-5*r)/2,r]
    dynamic=scene=="switch"
    if scene=="range":
        r=1/3
    elif scene=="confirm":
        r=.4
    else:r=1/3+4/15*(progress(t) if dynamic else 1)
    xb=lambda k:185+k*115
    arrow(b,99,351,862,351)
    arrow(b,99,351,99,116)
    T(113,93,"P",25,ink,True)
    T(842,386,"X",25,ink,True)
    for pr in (0,.5,1):
        T(57,351-pr*217,f"{pr:g}",23)
        if pr:dash(b,99,351-pr*217,800,351-pr*217,grey,1)
    dash(b,xb(3),133,xb(3),351,ink,3)
    T(xb(3),100,"Mean = 3",25,ink,True)
    for i,(k,p) in enumerate(zip(counts,pmf(r))):
        x=xb(k)
        h=max(p*217,0)
        b.rect(x-41,351-h,82,h,[pale,mint,peach][i],colors[i])
        T(x,383,k,26,ink,True)
        label=weights[i] if scene in ("confirm","range","high") else f"{p:.2f}"
        b.rect(x-36,307-h,72,30,"white")
        T(x,324-h,label,25,colors[i],True)
    return
