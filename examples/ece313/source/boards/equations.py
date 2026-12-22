"""Lay out complete expressions once. Select actual glyphs for each new term.

A cue's TeX is shared with the transcript. A split is a TeX substring at
which to start the next phrase, never a guessed percentage of a bitmap.
The font, sizes and positions of every glyph stay fixed through a reveal.
"""
from functools import lru_cache
from math import ceil
import re

from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path
from matplotlib.textpath import TextToPath
from matplotlib.transforms import Affine2D
from PIL import Image, ImageChops

INK="#162e46"
MATCH="#0072ab"
W, H=960,720
TOP,BOTTOM=404,574
MID=(TOP+BOTTOM)//2
MAX_WIDTH=884
MARGIN=32
PEN=TextToPath()
FONT=FontProperties(family="STIXGeneral",math_fontfamily="stix")


def math(text):
    return "$"+text.replace(r"\tfrac",r"\frac").replace(r"\dfrac",r"\frac")+"$"


@lru_cache(maxsize=1024)
def signature(text):
    glyphs, _, rules = PEN.get_glyphs_mathtext(FONT,math(text))
    return tuple(g[0] for g in glyphs),len(rules)


class Expression:
    def __init__(self, source):
        self.source=source
        glyphs,shapes,rules=PEN.get_glyphs_mathtext(FONT,math(source))
        self.names=tuple(g[0] for g in glyphs)
        self.glyphs=[]
        for name,x,y,scale in glyphs:
            self.glyphs.append(Affine2D().scale(scale).translate(x,y).transform_path(Path(*shapes[name])))
        self.rules=[Path(*r) for r in rules]
        boxes=[p.get_extents() for p in (*self.glyphs,*self.rules) if len(p.vertices)]
        x=min(b.x0 for b in boxes)
        y=min(b.y0 for b in boxes)
        self.translate=Affine2D().translate(MARGIN-x,MARGIN-y)
        self.canvas=(ceil(max(b.x1 for b in boxes)-x)+2*MARGIN,
                     ceil(max(b.y1 for b in boxes)-y)+2*MARGIN)
        raw=self._raster(self.glyphs,self.rules)
        self.box=raw.getbbox()
        assert self.box and min(*self.box[:2],raw.width-self.box[2],raw.height-self.box[3])>2, source
        w,h=self.box[2]-self.box[0],self.box[3]-self.box[1]
        self.scale=min(MAX_WIDTH/w,101/h,.54)
        self.size=max(1,round(w*self.scale)),max(1,round(h*self.scale))
        self.mask=self._fit(raw)
        self.width,self.height=self.size

    def _raster(self, glyphs, rules):
        out=RendererAgg(*self.canvas,72)
        ctx=out.new_gc()
        ctx.set_linewidth(0)
        ctx.set_snap(False)
        for path in (*glyphs,*rules):
            out.draw_path(ctx,path,self.translate,(1,1,1,1))
        ctx.restore()
        return Image.frombytes("RGBA",self.canvas,out.buffer_rgba()).getchannel("A")

    def _fit(self, raw):
        return raw.crop(self.box).resize(self.size,Image.Resampling.LANCZOS)

    @lru_cache(maxsize=256)
    def prefix(self, end):
        """Reserve the complete layout even when only its first terms are inked."""
        if end==len(self.source):return self.mask
        if end==0:return Image.new("L",self.size)
        part=self.source[:end].rstrip()
        # A split can precede a denominator, a factor inside a numerator or
        # the final addend of a grouped expression. Complete the open braces
        # only to count glyphs. All actual shapes still use the whole layout.
        depth=part.count("{")-part.count("}")
        completed=part+"}"*depth
        if self.source[end:end+1]=="{" and part.endswith("}") and r"\frac" in part:
            completed=part+r"{\ }"+"}"*depth
        elif depth and re.search(r"\\(?:t|d)?frac\{[^{}]*$",part):
            completed=part+r"}{\ }"+"}"*(depth-1)
        names,rules=signature(completed)
        if not names or self.names[:len(names)]!=names or rules>len(self.rules):
            raise ValueError(f"Check split after {part} in {self.source}")
        # Bound resampling halos by the coverage in the finished formula.
        mask=self._fit(self._raster(self.glyphs[:len(names)],self.rules[:rules]))
        return ImageChops.darker(self.mask,mask)

    @lru_cache(maxsize=128)
    def selection(self, text, occurrence=None):
        """Find a complete mathematical term, even inside a stacked fraction."""
        names,rules=signature(text)
        hits=[i for i in range(len(self.names)) if self.names[i:i+len(names)]==names]
        if not hits or occurrence is None and len(hits)!=1:
            raise ValueError(f"Expected one {text!r} in {self.source!r}, got {hits}")
        idx=hits[0 if occurrence is None else occurrence-1]
        subset=self.glyphs[idx:idx+len(names)]
        bars=[]
        if rules:
            # Include fraction and radical strokes whose span belongs to this term.
            boxes=[p.get_extents() for p in subset if len(p.vertices)]
            left,right=min(b.x0 for b in boxes)-15,max(b.x1 for b in boxes)+15
            bars=[r for r in self.rules if r.get_extents().x0>=left and r.get_extents().x1<=right]
            if len(bars)>rules:
                # A radical in a numerator can have the same horizontal
                # extent as the outer fraction. Only strokes within this
                # term's vertical span can belong to it.
                low,high=min(b.y0 for b in boxes)-3,max(b.y1 for b in boxes)+3
                bars=[r for r in bars if low<=r.get_extents().y0 and r.get_extents().y1<=high]
            if len(bars)!=rules:
                raise ValueError(f"Ambiguous rule in {text!r} of {self.source!r}")
        return ImageChops.darker(self.mask,self._fit(self._raster(subset,bars)))

    def select(self,key):
        return self.selection(*key) if isinstance(key,(tuple,list)) else self.selection(key)

    def stops(self,cuts):
        start=0
        result=[]
        for cue in cuts:
            key,number=cue if isinstance(cue,(tuple,list)) else (cue,1)
            options=[m.start()+start+1 for m in re.finditer(re.escape(key),self.source[start+1:])]
            if not options:raise ValueError(f"No {cue} after {start} in {self.source}")
            start=options[number-1]
            # An unfinished right-hand side must not look like a final
            # equality. Leave the operator beside the first term, so the reader
            # knows there is another term.
            more=re.match(r"(?:\\!)?(?:[+\-/]|\\(?:cdot|times|cup|cap)\b)",self.source[start:])
            result.append(start+(len(more[0]) if more else 0))
        result.append(len(self.source))
        last=self.prefix(0)
        for end in result:
            next_mask=self.prefix(end)
            assert ImageChops.subtract(next_mask,last).getbbox(),(self.source,cuts,end)
            last=next_mask
        return result


@lru_cache(maxsize=80)
def expression(tex):
    return Expression(tex)


def layout(prior, new):
    """Arrange up to two inputs and a result in the band below the plot."""
    if not prior:return [(480,MID,1)]
    left=max(p.width for p in prior)
    right=new.width
    gap=max(68,min(144,(MAX_WIDTH-left-right)//2))
    scale=min(1,(MAX_WIDTH-gap)/(left+right))
    space=BOTTOM-TOP-22
    if len(prior)==1 and scale<.9:
        # Stack long lines. A small stagger preserves the reading order.
        a=prior[0]
        scale=min(1,(space-16)/(a.height+new.height))
        top=MID-(16+new.height*scale)/2
        bottom=MID+(16+a.height*scale)/2
        return [(max(318,38+left*scale/2),top,scale),
                (min(642,W-38-right*scale/2),bottom,scale)]
    if len(prior)==2:
        scale=min(scale,(space-16)/sum(p.height for p in prior))
    x=480-(gap+right*scale)/2
    result=480+(gap+left*scale)/2,MID,scale
    if len(prior)==1:return [(x,MID,scale),result]
    return [(x,MID-8-prior[1].height*scale/2,scale),
            (x,MID+8+prior[0].height*scale/2,scale),result]


def box(mask,pos):
    x,y,scale=pos
    w,h=round(mask.width*scale),round(mask.height*scale)
    x0,y0=round(x)-w//2,round(y)-h//2
    return x0,y0,x0+w,y0+h


def place(img,mask,pos,alpha=1,color=INK):
    if alpha<=0:return
    x,y,x1,y1=box(mask,pos)
    if pos[2]!=1:mask=mask.resize((x1-x,y1-y),Image.Resampling.LANCZOS)
    if alpha<1:mask=mask.point(lambda a:a*alpha)
    img.paste(color,(x,y,x1,y1),mask)
