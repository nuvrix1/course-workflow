def draw(b,scene,t):
    from math import exp
    from .graph_tools import bell
    from worked.graphics import (blue, teal, ink, gold, pale, grey, peach, mint, light,
                               progress, panel, dash, arrow)
    T,L=b.text,b.line
    if scene in ("cable","spare","model","double","center"):
        def stock(y,length,label):
            widths=[length*5,length*5,800-10*length]
            x=80
            for i,w in enumerate(widths):
                fill,edge=(pale,blue) if i<2 else (peach,gold)
                b.rect(x,y,w,57,fill,edge)
                if w>50:T(x+w/2,y+28,label[i],27,edge,True,w-5,
                          on="!or twenty" if scene=="center" and i==2 else None)
                x+=w
        T(480,109,"160 cm",27,ink,True)
        arrow(b,385,109,80,109)
        arrow(b,575,109,880,109)
        if scene=="cable":
            b.rect(80,148,800,57,light,grey)
            for i in range(2):
                w=334*progress(t,.08+i*.4,.55+i*.4)
                if w>0:b.rect(80+i*334,265,w,57,pale,blue)
                if w>235:T(80+i*334+167,293,"X",28,blue,True)
            return
        if scene in ("spare","model"):
            stock(148,68,["X","X","H"])
            if scene=="model":
                panel(b,258,313,260,70,"Mean   70 cm")
                panel(b,678,313,315,70,"Std. dev.   4 cm",mint,teal)
            else:
                L([(830,229),(880,229)],gold,4)
                L([(830,221),(830,238)],gold,4)
                L([(880,221),(880,238)],gold,4)
                T(782,271,"10 cm reserve",25,gold,True)
            return
        stock(148,70,["70","70","20" if scene=="center" else "H"])
        v=progress(t)
        if scene=="double":
            stock(272,70+4*v,["74" if v==1 else "X"]*2+["H"])
            if v==1:
                for xx in (265,635):
                    T(xx,371,"+4 cm",24,blue,True)
                T(841,371,"−8 cm",24,gold,True,on="!eight centimeters for")
        return
    if scene in ("scale","reflect"):
        for i,(center,y,s,h,label) in enumerate([(70,227,45,124,"X"),(20,395,90,62,"H")]):
            tail=scene=="reflect"
            part=(1-progress(t))*.8
            bell(b,470,y,s,h,lo=1.25+part if tail and not i else None,
                 hi=-1.25-part if tail and i else None,shade=peach)
            T(88,y-44,label,32,ink,True)
            for j in (-1,0,1):
                xx=470+j*s*1.5
                L([(xx,y),(xx,y+8)],ink,3)
                T(xx,y+26,center+j*(12 if i else 6),23)
        return
    if scene=="table":
        from math import erfc,sqrt
        for i in range(4):
            for j in range(4):
                if i==j==0:continue
                x,y=183+j*192,157+i*70
                focus=i==2 and j==2
                heading=i==0 or j==0
                if focus:
                    panel(b,x,y,188,66,"?",peach,gold)
                    continue
                value=f"{1+i/10:.1f}" if j==0 else f"+0.0{j+3}" if i==0 else f"{erfc((1+i/10+(j+3)/100)/sqrt(2))/2:.5f}"
                highlight=(i==2 and j==0) or (j==2 and i==0)
                panel(b,x,y,188,66,value,peach if highlight else pale if heading else light,
                      gold if highlight else blue if heading else ink,27)
        T(183,157,"Q(z)",28,ink,True)
        return
    if scene in ("low","tail"):
        z=-1.25
        bell(b,474,361,104,226,hi=z,shade=peach)
        dash(b,344,248,344,361,gold,3)
        T(344,397,"10",27,gold,True)
        T(474,397,"20",27,ink,True)
        T(837,397,"H (cm)",24)
        if scene=="tail":
            # Mirror only the shaded area across the mean.
            for k in range(131,361):
                xx=474+k
                top=361-226*exp(-(k/104)**2/2)
                if k<131+230*progress(t) and top<354:
                    L([(xx,top+5),(xx,357)],mint,2)
            T(604,397,"30",27,teal,True)
            dash(b,604,248,604,361,teal,3)
            T(264,215,"−1.25 σ",23,gold,True)
            T(682,215,"+1.25 σ",23,teal,True,on="positive one")
        return
    z=1.25
    if scene=="goal":
        z+=progress(t)*(2.326-1.25)
    elif scene in ("inverse","size"):
        z=2.326
    elif scene=="round":
        z=2.326+.049*progress(t)
    bell(b,475,341,105,210,lo=z,shade=peach)
    dash(b,475+105*z,173,475+105*z,341,gold,3)
    T(475,379,"70",27,ink,True)
    if scene=="bound":
        T(475+105*z,379,"75",27,gold,True,on="!greater than")
    else:
        T(475+105*z,379,"79.5" if scene=="round" else "?",27,gold,True,
          on="moves the threshold" if scene=="round" else None)
    T(834,379,"X (cm)",24)
    if scene in ("goal","inverse","size","round"):
        text="?" if scene=="goal" else "1%" if scene!="round" else "< 1%"
        T(815,209,text,28,gold,True,on="can only decrease" if scene=="round" else None)
        arrow(b,818,235,754,327,gold,3)
