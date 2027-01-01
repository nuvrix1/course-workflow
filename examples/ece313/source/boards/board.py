"""The teaching board. Coordinates above y=575 are reserved for figures and mathematics."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import math
import numpy as np
from pathlib import Path
from matplotlib import get_data_path

FONT_ROOT = Path(get_data_path()) / "fonts" / "ttf"
SCENES = ['u01-feasible', 'u01-overview', 'u01-summary', 'u01-unbounded', 'u02-overview', 'u02-recover', 'u02-shift', 'u02-summary', 'u03-overview', 'u03-restart', 'u03-summary', 'u04-exposure', 'u04-overview', 'u04-summary', 'u05-compress', 'u05-overview', 'u05-summary', 'u05-window', 'u06-overview', 'u06-quantile', 'u06-split', 'u06-summary', 'u07-cells', 'u07-endpoint', 'u07-overview', 'u07-rank', 'u07-summary', 'u08-edges', 'u08-overlap', 'u08-overview', 'u08-summary', 'u09-overview', 'u09-split', 'u09-summary', 'u10-average', 'u10-overview', 'u10-slope', 'u10-summary', 'u11-design', 'u11-overview', 'u11-separate', 'u11-summary']

ink='#172f4b'; blue='#1566a2'; pale='#dcecf7'; teal='#057767'; gold='#c5501f'; grey='#677888'; light='#e9eef1'; mint='#cdece4'; peach='#fbe0cf'
@lru_cache(None)
def font(size,bold=False):
    return ImageFont.truetype(str(FONT_ROOT / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)
class Board:
    def __init__(self,lettering=None):
        self.im=Image.new('RGB',(960,720),'white')
        self.d=ImageDraw.Draw(self.im)
        self.lettering=lettering
    def text(self,x,y,value,size=28,color=ink,bold=False,width=870,*,on=None):
        """Print the finished figure or collect fixed labels for a timed reveal."""
        while font(size,bold).getlength(str(value))>width:size-=1
        if on is not None and self.lettering is not None:
            self.lettering.append((on,x,y,str(value),size,color,bold))
            return
        self.d.text((x,y),str(value),fill=color,font=font(size,bold),anchor='mm')
    def line(self,pts,color=ink,w=3):
        self.d.line(pts,fill=color,width=w,joint='curve')
    def dot(self,x,y,r=9,c=teal):
        self.d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def rect(self,x,y,w,h,c=pale,edge=None):
        self.d.rectangle((x,y,x+w,y+h),fill=c,outline=edge,width=2)
def pilot(b,kind,k,t):
    L=b.line;T=b.text; R=b.rect; D=b.dot
    if kind=='bits':
        for i in range(8):
            x=120+i%4*181; y=140+145*(i//4)
            survives=i>0 if k!=3 else i in (1,2,4)
            good=i>=4 and survives
            keep= k!=0 and t>.15+.055*i
            R(x,y,170,112, mint if keep and good else pale if keep and survives else light if keep else 'white',grey)
            T(x+85,y+57,format(i,'03b'),44,teal if keep and good else ink,True)
            if keep and not survives:L([(x+13,y+85),(x+155,y+26)],gold,5)
        if k and t>.7:T(480,433,'First bit = 1' if k!=3 else 'Exactly one 1',25,teal,True)
    elif kind=='tree':
        T(285,113,'Rates given the route' if not k else 'Expected counts in 100 packets',25,ink,True)
        T(104,265,'Packet' if not k else '100 packets',23,ink,True,175)
        for i in range(2):
            y=174+i*185
            a=min(1,t*3) if k==0 else 1
            L([(190,265),(190+127*a,265+(y-265)*a)],blue,4)
            if a==1:
                tag=(['Tunnel  ·  20','Hill  ·  80'] if k else ['Tunnel  ·  1/5','Hill  ·  4/5'])[i]
                T(421,y,tag,26,ink,True,203)
            for j in range(2):
                yy=y-44+88*j
                a=min(1,max(0,(t-.32)*2)) if k==0 else 1
                selected=k and j==0 and (k!=2 or i==0) and (k!=1 or t>i*.5)
                L([(530,y),(530+120*a,y+(yy-y)*a)],teal if selected else grey,6 if selected else 3)
                if a==1:
                    val=[['1/2','1/2'],['1/4','3/4']][i][j] if not k else str([[10,10],[20,60]][i][j])
                    T(775,yy,('Warning' if not j else 'Clear')+'   '+val,26,teal if selected else grey,selected)
    elif kind=='grid':
        for i in range(4):
            T(299+78*i,121,i+1,25,grey)
            T(230,175+78*i,i+1,25,grey)
            for j in range(4):
                x=299+78*j;y=175+78*i
                active=i%2==1 and (k>0 or t>i*.23)
                R(x-37,y-37,74,74,pale if active else peach if k==3 else light)
                if k in (1,2) and i+j==(3 if k==1 else 6) and (t>=.22*i):D(x,y,16,teal if active else gold)
        for i,v in enumerate(['Even first','Sum = 5','Sum = 8','Odd first']):
            if i==0 or i==k:
                y=202 if not i else 281
                if i in (1,2):D(641,y,15,teal)
                else:R(625,y-17,32,32,pale if not i else peach)
                T(783,y,'Sum 5, even first' if i==1 else v,24 if i==1 else 27,ink,True)
        if k==1:
            D(641,360,15,gold)
            T(785,360,'Sum 5, odd first',24,gold,True)
    elif kind=='cards':
        if k==4:
            T(480,123,'Tests for mutual independence',28,ink,True)
            for i,test in enumerate(('A and B','B and C','A and C','A, B and C')):
                y=188+65*i
                color=teal if i<3 else gold
                R(216,y-25,527,50,mint if i<3 else peach)
                T(368,y,test,26,ink,True)
                T(614,y,'Pass' if i<3 else 'Fail',26,color,True)
            T(480,439,'Required equality for the triple',24,ink,True)
            return
        rows=['000','011','101','110'] if k!=5 else [format(i,'03b') for i in range(8)]
        for h in range(len(rows)//4):
            mid=480 if len(rows)==4 else 275+410*h
            for j in range(3):T(mid+(j-1)*110,125,'ABC'[j],29,ink,True)
            for i in range(4):
                row=rows[4*h+i];y=182+i*70
                col=light
                if k in (1,2) and row[0]=='1' and (k==2 or t>.18):col=pale
                if k in (3,4,5) and row[:2]=='11' and t>.2:col=mint
                R(mid-165,y-30,330,60,col)
                for j,v in enumerate(row):
                    x=mid+(j-1)*110
                    D(x,y,21,gold if v=='1' else grey)
                    if v=='0':D(x,y,17,'white')
                    else:T(x,y,'1',22,'white',True)
        if k<5:
            T(145,224,'○   Off',26,grey);T(145,293,'●   On',26,gold)
    elif kind=='bin':
        from itertools import combinations
        vals=list(combinations(range(4),2))
        if k<=1:
            for i,pair in enumerate(vals[:1] if k==0 else vals):
                if k==1 and i>5.99*t:continue
                for j in range(4):
                    x=(317 if not k else 143+(i%2)*400)+110*j if not k else 156+(i%2)*400+84*j
                    y=256 if k==0 else 159+i//2*105
                    R(x-36,y-33,72,66,light if not k else peach if j in pair else mint)
                    T(x,y,'?' if not k else 'L' if j in pair else 'D',32,ink,True)
        else:
            T(480,121,'Losses in four packets',24,grey)
            L([(140,390),(820,390)])
            for j in range(5):
                x=177+j*150;v=math.comb(4,j)*.25**j*.75**(4-j)
                h=530*v*(t if k==2 else 1)
                R(x,390-h,84,h,teal if k==3 and j>=2 and j<5*t+2 else blue)
                T(x+42,418,j)
    elif kind=='wait':
        if k==2:
            T(480,118,'First delivery',26,ink,True)
            for j,stop in enumerate((1,3,5,7)):
                y=184+74*j
                T(164,y,'Try '+str(stop),25,ink,True)
                for i in range(stop):
                    delivered=i==stop-1
                    x=303+77*i
                    R(x-31,y-26,62,52,mint if delivered else light)
                    T(x,y,'✓' if delivered else '×',28,teal if delivered else grey,True)
            return
        if k in (3,4):
            T(480,137,"Third delivery on attempt 7",27,ink,True)
            for i in range(7):
                x=153+109*i
                T(x,206,i+1)
                known=k==4 or t>=(.2 if i==6 else .75)
                sent=i in (1,3,6)
                col=gold if i==6 else teal
                R(x-46,248,92,77,(peach if i==6 else mint) if known and sent else light)
                T(x,287,('✓' if sent else '×') if known else '?',30,
                  col if sent and known else grey,True)
            if k==3 and t>=.2:
                L([(117,345),(117,363),(735,363),(735,345)],blue,3)
                T(426,399,'Two earlier successes' if t>=.75 else 'Six positions',24,blue,True)
                T(807,382,'Fixed',23,gold,True)
            if k==4:
                for j,(a,z) in enumerate([(0,1),(2,3),(4,6)]):
                    x=153+109*a; w=109*(z-a)
                    if t>(.2+.3*j):
                        L([(x-35,344),(x-35,365),(x+w+35,365),(x+w+35,344)],blue,3)
                        T(x+w/2,397,str(z-a+1)+' tries',23,blue)
            return
        T(480,137,'Attempt number',24,grey)
        for i in range(7):
            x=153+109*i
            T(x,210,i+1)
            if i>3 or k==1 and i>7*t:continue
            val='?' if k==0 else '✓' if i==3 else '×'
            R(x-46,248,92,77,mint if val=='✓' else light)
            T(x,287,val,30,teal if val=='✓' else grey,True)
    else:raise ValueError(kind)
def drawing(u,film,cue,progress,lettering=None):
    """The diagram alone, in the coordinates used by each scene."""
    b=Board(lettering)
    if film['slug'] in ('worked','example'):
        from importlib import import_module
        package='worked' if film['slug']=='worked' else 'second'
        import_module(package+'.u'+u).draw(b,cue['art'],progress)
    elif "u"+u+"-"+film["slug"] in SCENES:
        from importlib import import_module
        import_module('paths.u'+u).draw(b,cue['art'],progress)
    elif u=='03':
        kind,k=cue['art'].split()
        pilot(b,kind,int(k),progress)
    else:
        from importlib import import_module
        import_module('art'+u).draw(b,cue['art'],progress)
    return b.im


def figure(u,film,cue,progress,lettering=None):
    # The diagram artists all use the same coordinate system. Reclaim the
    # old heading area without stretching the plots or changing their axes.
    art=drawing(u,film,cue,progress,lettering)
    return art.crop((0,70,960,474))


def label_mask(x,y,text,size,color,bold):
    """The fixed position of a delayed label, in the same crop as figure()."""
    mask=Image.new("L",(960,404))
    ImageDraw.Draw(mask).text((x,y-70),text,fill=255,font=font(size,bold),anchor="mm")
    bounds=mask.getbbox()
    if not bounds or min(bounds[0],bounds[1],960-bounds[2],404-bounds[3])<=0:
        raise ValueError(("Clipped diagram lettering",text,bounds))
    return bounds,mask.crop(bounds),color


@lru_cache(maxsize=1)
def backdrop():
    """Fade behind the last equation and leave room for two lines of captions."""
    image = Image.new("RGB", (960, 720), "white")
    draw = ImageDraw.Draw(image)
    for y in range(480, 720):
        t = (y-480) / 239
        draw.line((0, y, 959, y), fill=(round(255-127*t), round(255-55*t), 255))
    return image


def frame(u,film,cue,progress,portion=0):
    """Preview one isolated illustration. See motion.Stage.render for full lessons."""
    result=backdrop().copy()
    result.paste(figure(u,film,cue,progress))
    if portion and cue['eq']:
        from equations import expression, place
        place(result,expression(cue['eq']).mask,(480,487,1))
    return result
