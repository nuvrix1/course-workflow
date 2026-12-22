"""Simple emphasis marks for the teaching board."""


def ring(b,x,y,color,r=17):
    b.d.ellipse((x-r,y-r,x+r,y+r),outline=color,width=4)


def bell(b,c,y,sd,h,*,left=-3.5,right=3.5,lo=None,hi=None,shade=None,color=None):
    """A Gaussian in z coordinates with an exact cut, including moving endpoints."""
    from math import exp,ceil
    from worked.graphics import blue, mint, arrow
    def points(a,z):
        n=ceil((z-a)*sd/2)+1
        return [(c+sd*v, y-h*exp(-v*v/2)) for v in (a+(z-a)*i/n for i in range(n+1))]
    if lo is not None or hi is not None:
        a=left if lo is None else max(lo,left)
        z=right if hi is None else min(hi,right)
        if a<z:
            b.d.polygon([(c+sd*a,y),*points(a,z),(c+sd*z,y)],shade or mint)
    arrow(b,c+sd*left-5,y,c+sd*right+22,y)
    b.line(points(left,right),color or blue,5)
