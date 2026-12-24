def draw(b,scene,t):
    from math import exp
    from worked.graphics import (blue, teal, ink, gold, pale, grey, peach, mint, light,
                               progress, panel, dash, arrow)
    T,L,D=b.text,b.line,b.dot
    def tick(x,y,value,color=ink):
        L([(x,y-3),(x,y+9)],color,3)
        T(x,y+34,value,25,color,True)
    def density(x,y,w,s,h,k,color=teal):
        # Fixed horizontal scale in millimeters. Height tracks the reciprocal
        # spread, so that narrower curves keep their area.
        arrow(b,x-w-9,y,x+w+22,y,ink,3)
        curve=lambda a:(x+a,y-h*exp(-.5*(a/s)**2))
        for sign in (-1,1):
            cut=sign*k
            hcut=curve(cut)[1]
            b.d.polygon([(x+cut,y)]+[curve(sign*i) for i in range(round(k),w+1)]
                        +[(x+sign*w,y)],'#f0a873')
            L([(x+cut,y),(x+cut,hcut)],gold,4)
            dash(b,x+cut,hcut,x+cut,min(y-64,hcut-15),gold,3)
        L([curve(i) for i in range(-w,w+1)],color,5)
        tick(x,y,0)
    if scene in ("scanner","average"):
        L([(141,236),(818,236)],ink,6)
        for i in range(21):
            x=141+677*i/20
            L([(x,236),(x,212 if i%5 else 193)],ink,3)
        b.d.rounded_rectangle((141,253,818,297),10,fill=light,outline=grey,width=3)
        a=141+677*progress(t) if scene=="scanner" else 818
        dash(b,a,179,a,319,teal,5)
        b.d.rounded_rectangle((a-43,112,a+43,173),8,fill=pale,outline=blue,width=3)
        L([(a-28,157),(a+28,157)],blue,6)
        arrow(b,475,348,141,348,blue)
        arrow(b,485,348,818,348,blue)
        T(480,405,"True length   μ",28,blue,True)
    elif scene in ("miss","allow","bound","size"):
        T(480,135,"Average reading − true length   (mm)",28,ink,True)
        for x,color,label,txt in [(157,peach,"Too short",gold),(480,mint,"Within tolerance",teal),(803,peach,"Too long",gold)]:
            width=198 if x!=480 else 448
            b.rect(x-width/2,218,width,75,color)
            T(x,255,label,24,txt,True,width-8)
        arrow(b,43,312,919,312)
        for x,v in [(256,"−4"),(480,"0"),(704,"4")]:
            L([(x,293),(x,311)],ink,2)
            tick(x,312,v)
        if scene!="miss":
            T(480,406,"Both tails together   ≤   5%",25,gold,True)
    elif scene in ("challenge","same","limit"):
        for j,(n,d) in enumerate([(9,4),(36,2)]):
            x=252+451*j
            T(x,125,f"{n} scans",26,ink,True)
            if scene=="challenge":
                panel(b,x,256,353,91,f"Tolerance   ±{d} mm",pale,blue,26)
                T(x,369,"Miss probability?",24,gold,True)
            else:
                density(x,349,184,49/(1+j),79*(j+1),98/(1+j),teal if j else blue)
                for sign in [-1,1]:
                    tick(x+sign*98/(j+1),349,("−" if sign<0 else "")+str(d),gold)
        if scene!="challenge": T(480,436,"Error   (mm)",24,grey,True)
    else:
        if scene=="lln":
            f=1+progress(t)
        else:
            f=1
        symbolic=scene in ('gaussian','standard','split')
        s=142 if symbolic else 102/f
        z=1.96 if scene=='cutoff' else 2
        h=158 if symbolic else 112*f
        density(480,361,371,s,h,z*102)
        T(480,104,"Error   (mm)",26,ink,True)
        for sign in (-1,1):
            c=480+sign*102*z
            tick(c,361,"−4" if sign<0 else "4",gold)
            if scene in ("split","cutoff"):
                T(c+53*sign,210,"Q(z)",28,gold,True)
                arrow(b,c+53*sign,237,c+30*sign,323 if symbolic else 341,gold)
        if scene in ("standard","gaussian"):
            T(480,436,"Distance in standard errors?",24,grey,True)
        if scene=="lln":T(480,436,"Same tolerance, more scans",24,grey,True)
