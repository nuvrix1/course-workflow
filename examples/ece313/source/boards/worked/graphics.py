"""Board primitives shared by the worked cases. No UI or external assets."""
from math import atan2, cos, sin, hypot
from board import ink, blue, grey, gold, teal, pale, peach, mint, light

__all__ = ["ink", "blue", "grey", "gold", "teal", "pale", "peach", "mint", "light",
           "arrow", "dash", "progress", "panel", "bar", "caption", "axes"]


def progress(t,a=0,b=1):
    s = min(1,max(0,(t-a)/(b-a)))
    return s*s*(3-2*s)


def arrow(b,x,y,a,z,color=ink,w=3,size=14):
    angle=atan2(z-y,a-x)
    c,s=cos(angle),sin(angle)
    u,v=a-c*size,z-s*size
    b.line([(x,y),(u+c,v+s)],color,w)
    b.d.polygon([(a,z),(u-s*size/2,v+c*size/2),(u+s*size/2,v-c*size/2)],color)


def dash(b,x,y,a,z,color=grey,w=2,d=8):
    length = hypot(a-x,z-y)
    if length < 1: return
    for i in range(0,int(length),2*d):
        start=i/length
        stop=min(i+d,length)/length
        b.line([(x+(a-x)*start, y+(z-y)*start),(x+(a-x)*stop,y+(z-y)*stop)],color,w)


def panel(b,x,y,w,h,label,fill=pale,color=blue,size=29):
    b.d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=9,fill=fill,outline=color,width=2)
    b.text(x,y,label,size,color,True,w-14)


def bar(b,x,y,w,h,fill=blue,edge=None):
    if h>0 and w>0:
        b.rect(x-w/2,y-h,w,h,fill,edge)


def caption(b,x,y,lines,width=345):
    for j,label in enumerate(lines):
        if not label:continue
        if isinstance(label,str):
            label = label, ink if j==0 else teal if j==1 else gold
        b.text(x,y+56*j,label[0],28,label[1],j==0,width,on=label[2] if len(label)>2 else None)


def axes(b,x,y,w,h,hlabel="",vlabel="",xt=(),yt=()):
    arrow(b,x-8,y,x+w+18,y)
    if h:arrow(b,x,y+8,x,y-h-18)
    if hlabel:b.text(x+w+36,y,hlabel,25,ink,True)
    if vlabel:b.text(x,y-h-40,vlabel,25,ink,True)
    for d,txt in xt:
        b.line([(x+d,y-6),(x+d,y+6)],ink)
        b.text(x+d,y+25,txt,23)
    for d,txt in yt:
        b.line([(x-6,y-d),(x+6,y-d)],ink)
        b.text(x-30,y-d,txt,23)
