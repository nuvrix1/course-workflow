"""Schedule board gestures and equation changes using caption word positions."""
from bisect import bisect_right
from dataclasses import dataclass
from functools import cache
from importlib import import_module
from math import ceil, floor, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from board import figure, label_mask
from equations import expression, layout, place, box, MATCH, MID

FPS=20
FADE=8                     # 400 ms of new ink
SETTLE=6                   # 300 ms at rest


@dataclass(frozen=True)
class Mark:
    word:str
    key:object
    offset:int=-1
    seconds:float=1.35
    style:str="underline"
    before:bool=False


@dataclass(frozen=True)
class Link:
    step:int
    source:object
    target:object=None
    offset:int=-1


@dataclass(frozen=True)
class Direction:
    first:object=None
    additions:tuple=()
    keep:int=0
    pair:int=0
    links:tuple=()
    marks:tuple=()
    motion:object=None


def show(first=None,*additions,keep=0,pair=0,links=(),marks=(),motion=None):
    """Add each term on its caption phrase. Prefix an answer phrase with !."""
    return Direction(first,additions,keep,pair,tuple(links),tuple(marks),motion)


@cache
def directions(unit):
    if not (Path(__file__).parent/("u"+unit+".py")).exists():return {}
    return import_module(".u"+unit,__name__).SCENES


@cache
def drawings(unit):
    """Optional (caption phrase, target progress, seconds) for diagram changes."""
    if not (Path(__file__).parent/("u"+unit+".py")).exists():return {}
    return getattr(import_module(".u"+unit,__name__),"DRAWINGS",{})


def word_index(cue,phrase,after=-1):
    line=cue['say']
    if phrase is None:
        old=cue.get("trigger",0)
        return old if isinstance(old,int) else len(line[:line.index(old)].split())
    if isinstance(phrase,int):
        assert after<phrase<len(line.split()),(phrase,line)
        return phrase
    def words(text):
        return [s.strip(",.?!:;\"").lower() for s in text.split()]
    source=words(line)
    target=words(phrase.lstrip("!"))
    for i in range(after+1,len(source)):
        if source[i:i+len(target)]==target:return i
    raise ValueError(f"Cannot locate {phrase!r} after {after} in {line}")


def onset(seconds):
    return ceil(seconds*FPS-1e-7)


def ease(t):
    """Accelerate, travel steadily and brake before the next term."""
    if t<=0 or t>=1:return min(1,max(0,t))
    if t>.5:return 1-ease(1-t)
    ramp=.28
    traveled=(t-ramp*sin(pi*t/ramp)/pi)/2 if t<ramp else t-ramp/2
    return traveled/(1-ramp)


def interpolate(start,end,x,y=None):
    y=x if y is None else y
    return tuple(a+(b-a)*t for a,b,t in zip(start,end,(x,y,y)))


class Stage:
    """One passage. Video edits, captions and QA share the same timing map."""
    def __init__(self,u,film,index,timing,prev):
        self.name=f"u{u}-{film['slug']}.{index+1}"
        self.unit,self.film=u,film
        self.cue=cue=film['cues'][index]
        self.prev=prev
        key=f"{film['slug']}.{index+1}"
        self.spec=spec=directions(u).get(key,Direction())
        self.drawing=drawings(u).get(key)
        self.panel=expression(cue["eq"]) if cue["eq"] else None
        self.row=row=timing.copy()
        self.start=onset(row['start'])
        self.reading=floor(row['reading_end']*FPS)
        self.end=onset(row['end'])
        # The next caption starts after the question and its reading
        # hold. Keep all givens on the board until its first word.
        self.turn=self.start
        row.pop("question_until",None)
        if prev and prev.cue["say"].endswith("?"):
            self.turn=onset(row["words"][0])
            row["question_until"]=self.turn/FPS
        self.terms=[]
        self.ink=[]
        self.marks=[]
        self.links=[]
        self.shift=None
        self.keep=spec.keep
        self.pair=spec.pair
        if spec.keep:
            if (not self.panel or not prev or spec.keep not in (1,2)
                    or len(prev.panels)<spec.keep or spec.pair):
                raise ValueError("Expected one or two preceding equations")
        self.prior=prev.panels[-spec.keep:] if spec.keep else []
        self.panels=self.prior+[self.panel] if self.panel else []
        self.pos=layout(self.prior,self.panel) if self.panel else []
        if self.panel:
            marks=[spec.first]+[phrase for phrase,key in spec.additions]
            breaks=[key for phrase,key in spec.additions]
            last=-1
            for phrase,end in zip(marks,self.panel.stops(breaks),strict=True):
                last=word_index(cue,phrase,last)
                at=onset(row['words'][last])
                if self.ink and at-self.ink[-1]<FADE:
                    raise ValueError(f"Ink overlaps near {phrase}: {self.ink} → {at}")
                if at+FADE>self.reading:
                    raise ValueError(f"No hold before the quiet interval at {phrase}")
                result=isinstance(phrase,str) and phrase.startswith("!")
                self.terms.append(dict(word=last,until=end,result=result))
                self.ink.append(at)
        elif spec.first is not None or spec.additions or spec.pair:
            raise ValueError("A reveal needs an equation")
        row["ink"]=self.terms
        row["reveal"]=row["words"][self.terms[0]["word"]] if self.terms else None
        row["retain"]=self.keep
        row["pair"]=self.pair
        self._diagram()
        self._schedule()
        self._labels()
        self._emphasis()

    def _timed_drawing(self,cap):
        """Hold between changes of givens. Finish before any algebra starts."""
        points={self.turn:0.}
        last=-1
        progress=0.
        self.row['drawing']=[]
        for phrase,target,seconds in self.drawing:
            last=word_index(self.cue,phrase,last)
            at=onset(self.row['words'][last])
            count=round(seconds*FPS)
            end=at+count
            if not (0<count and max(points)<=at and end<=self.start+cap and progress<target<=1):
                raise ValueError(f"Check drawing time for {self.name} on {phrase!r}")
            for j in range(1,count,2):
                points[at+j]=progress+(target-progress)*j/count
            points[end]=progress=target
            self.row['drawing'].append(dict(word=last,target=target,end=end/FPS))
        assert progress==1,self.name
        return points

    def _diagram(self):
        spec,cue,row=self.spec,self.cue,self.row
        cap=self.ink[0]-SETTLE-self.start if self.ink else self.reading-self.start
        row.pop("drawing",None)
        if self.drawing:
            assert spec.motion is None and 'motion_seconds' not in cue,self.name
            points=self._timed_drawing(cap)
        else:
            length=self._duration(max(0,cap-(self.turn-self.start)))
            points={self.turn+j:j/length if length else 1. for j in [*range(0,length,2),length]}
        # Deduplicate stationary artwork without shortening the pause.
        sequence={}
        previous=None
        for at,progress in points.items():
            lettering=[]
            data=figure(self.unit,self.film,cue,progress,lettering).tobytes()
            if data!=previous:sequence[at]=progress
            previous=data
        self.draws=sequence
        self.lettering=lettering
        # A single cut has no drawing motion or settling interval.
        self.motion=max(sequence) if len(sequence)>1 else self.start
        row['motion_end']=self.motion/FPS

    def _labels(self):
        """Add a number or sign in place, after the plot stops moving."""
        self.labels=[]
        self.row.pop("labels",None)
        for phrase,*args in self.lettering:
            index=word_index(self.cue,phrase)
            at=onset(self.row["words"][index])
            if (at<max(self.turn,self.motion) or at+FADE>self.reading or
                (self.shift and self.shift[1]<at+FADE and at<self.shift[2]+SETTLE)):
                raise ValueError(f"Check label {args[2]!r} at {phrase!r} in {self.name}")
            result=isinstance(phrase,str) and phrase.startswith("!")
            if result and not self.prev:
                raise ValueError("The poster cannot show an answer")
            self.labels.append((at,*label_mask(*args)))
            self.row.setdefault("labels",[]).append(dict(word=index,text=args[2],result=result))

    def _duration(self,cap):
        spec,cue=self.spec,self.cue
        if spec.motion is not None:
            length=round(FPS*spec.motion)
        elif 'motion_seconds' in cue:
            length=round(FPS*cue['motion_seconds'])
        else:
            if self.keep:
                # Give an actual drawing at least a second before using the
                # remaining time for a slide. Shorter intervals use a dissolve.
                ideal=30 if self.keep==1 else 37
                if cap>=ideal+FPS+5:cap-=ideal+5
                else:cap=max(0,cap-FADE-1)
            length=min(cap,5*FPS if self.ink else min(6*FPS,round(.7*(self.reading-self.start))))
            if length<7:length=0
        if self.prev and self.prev.cue['art']==cue['art']:length=0
        assert 0<=length<=cap,(length,cap)
        return length

    def _schedule(self):
        """Use a quiet span of board time. Never shorten a prediction hold."""
        if self.pair:
            if not 1<=self.pair<len(self.ink):raise ValueError("Check slide_pair step")
            start=self.ink[self.pair-1]+FADE+11
            end=self.ink[self.pair]-SETTLE
            if end-start>=16:
                self.shift=("slide",max(start,end-20),end)
        elif self.keep:
            start=max(self.turn,self.motion+(4 if self.motion>self.start else 0))
            end=self.ink[0]-SETTLE
            for pen in self.spec.marks:
                if pen.offset<0:
                    at=onset(self.row['words'][word_index(self.cue,pen.word)])
                    if pen.before:start=max(start,at+round(pen.seconds*FPS)+3)
                    else:end=min(end,at-2)
            if len(self.prev.panels)>self.keep:start+=FADE
            ideal,minimum=(29,23) if self.keep==1 else (36,30)
            if end-start>=minimum:
                self.shift=("slide",max(start,end-ideal),end)
            else:
                # Retire the old positions before any new ink. Near-immediate
                # introductions use a stationary placement, not a fast slide.
                if not any(p.before for p in self.spec.marks):start=max(self.turn,self.motion)
                if end-start<FADE:raise ValueError(f"Not enough time to settle ({end-start} frames)")
                self.shift=("dissolve",end-FADE,end)
        self.retire=None
        if self.prev and len(self.prev.panels)>self.keep:
            if self.keep:
                if self.shift[1]-FADE>=self.turn:self.retire=self.shift[1]-FADE
            elif self.motion==self.start and (not self.ink or self.ink[0]-self.turn>=FADE):
                self.retire=self.turn
        self.row["shift"]=dict(kind=self.shift[0],start=self.shift[1]/FPS,end=self.shift[2]/FPS) if self.shift else None
        self.row["retire"]=None if self.retire is None else self.retire/FPS


    def _emphasis(self):
        row=self.row
        row["marks"]=[]
        row["links"]=[]
        intervals=[]
        for mark in self.spec.marks:
            if not -self.keep<=mark.offset<=0:raise ValueError(mark)
            index=word_index(self.cue,mark.word)
            a=onset(row["words"][index])
            b=a+round(FPS*mark.seconds)
            if not a>=self.motion or not b<=self.reading or b-a<10:raise ValueError(mark)
            if mark.before:
                if not self.shift or mark.offset>=0 or b>self.shift[1]:raise ValueError("Check pre-slide marking")
            elif self.shift and a<self.shift[2]:raise ValueError("A moving mark")
            if any(a<f<b for f in self.ink):raise ValueError("Mark overlaps new ink")
            # A shared factor can appear above and below a fraction bar.
            # Draw the two short strokes together as one cancellation.
            keys=mark.key if isinstance(mark.key,list) else [mark.key]
            terms=[self.panels[mark.offset-1].select(key) for key in keys]
            if mark.offset==0:
                visible=bisect_right(self.ink,a-FADE)
                if not visible:raise ValueError("Mark before the equation")
                mask=self.panel.prefix(self.terms[visible-1]["until"])
                from PIL import ImageChops
                if any(ImageChops.subtract(t,mask).getextrema()[1]>10 for t in terms):
                    raise ValueError("Mark before the term")
            intervals.append((a,b))
            for term in terms:
                self.marks.append((a,b,mark.offset,term.getbbox(),mark.style,mark.before))
            details=dict(word=index,offset=mark.offset,term=mark.key,style=mark.style,end=b/FPS)
            if mark.before:details["before"]=True
            row["marks"].append(details)
        for link in self.spec.links:
            if not -self.keep<=link.offset<0 or not 1<=link.step<=len(self.ink):raise ValueError(link)
            a=self.ink[link.step-1]
            b=min(a+38,self.reading,*[f for f in self.ink if f>a],*[f for f,g in intervals if f>a])
            if b-a<14:raise ValueError(f"Short link {link} ({b-a} frames)")
            src=self.prior[link.offset].select(link.source)
            dst=self.panel.select(link.target or link.source)
            prefix=self.panel.prefix(self.terms[link.step-1]["until"])
            from PIL import ImageChops
            if ImageChops.subtract(dst,prefix).getextrema()[1]>10:
                raise ValueError(f"Target still hidden in {link}")
            self.links.append((a,b,link.offset,src,dst))
            intervals.append((a,b))
            row["links"].append(dict(step=link.step,offset=link.offset,source=link.source,
                                     target=link.target or link.source,end=b/FPS))
        spans=sorted(intervals)
        if any(b>c for (a,b),(c,d) in zip(spans,spans[1:])):
            raise ValueError("Two simultaneous gestures")

    def frames(self):
        """The first frame of each still and every frame of deliberate motion."""
        frames={self.start,*self.draws}
        if self.shift:frames.update(range(self.shift[1],self.shift[2]+1))
        if self.retire is not None:frames.update(range(self.retire,self.retire+FADE))
        for at in self.ink:frames.update(range(at,at+FADE))
        for at,*_ in self.labels:frames.update(range(at,at+FADE))
        for a,b,*_ in self.links:frames.update(range(b-8,b+1))
        for a,b,*_ in self.marks:
            frames.update(range(a,a+8))
            frames.update(range(b-7,b+1))
        assert min(frames)==self.start and max(frames)<=self.reading,(self.name,frames)
        return sorted(frames)

    def positions(self,at):
        old=self.prev.pos if self.prev else []
        result=[]
        if self.retire is not None and at<self.retire+FADE-1:
            fade=1-ease((at-self.retire+1)/FADE)
            for j in range(len(old)-self.keep):
                result.append((self.prev.panels[j].mask,old[j],fade))
        if self.shift:
            mode,a,b=self.shift
            t=ease((at-a)/(b-a))
        else:t=1
        for j in range(self.keep):
            start=old[j-self.keep]
            end=self.pos[j]
            mask=self.prior[j].mask
            if mode=="slide":
                tx,ty=t,t
                if self.keep==2:
                    # Lift the rows apart before moving two inputs together.
                    tx=t*t*(2-t)
                    # Full-width inputs need a little more vertical travel
                    # before either of them can cross the center line.
                    lift=5 if start[2]<end[2] or start[2]==1 else 4
                    ty=1-(1-t)**lift
                result.append((mask,interpolate(start,end,tx,ty),1))
            else:
                if t<1:result.append((mask,start,1-t))
                if t>0:result.append((mask,end,t))
        visible=bisect_right(self.ink,at)
        if visible:
            term=self.terms[visible-1]
            fade=min(1,(at-self.ink[visible-1]+1)/FADE)
            mask=self.panel.prefix(term["until"])
            if fade<1:
                last=self.panel.prefix(self.terms[visible-2]["until"] if visible>1 else 0)
                mask=Image.blend(last,mask,fade)
            pos=self.pos[-1]
            if self.pair and t<1:
                first=self.panel.prefix(self.terms[self.pair-1]["until"])
                x0,_,x1,_=first.getbbox()
                pos=(480+(self.panel.width-x0-x1)/2*(1-t),MID,1)
            result.append((mask,pos,1))
        return result

    def render(self,at,diagram=None):
        if not self.start<=at<self.end:raise ValueError(f"{self.name} outside passage at {at}")
        if at<self.turn:
            return self.prev.render(self.prev.end-1)
        img=Image.new("RGB",(960,720),"white")
        if diagram is None:
            progress=self.draws[max(j for j in self.draws if j<=at)]
            diagram=figure(self.unit,self.film,self.cue,progress,[])
        img.paste(diagram)
        for start,bounds,mask,color in self.labels:
            if at<start:continue
            alpha=min(1,(at-start+1)/FADE)
            img.paste(color,bounds,mask if alpha==1 else mask.point(lambda v:round(v*alpha)))
        for mask,pos,alpha in self.positions(at):
            place(img,mask,pos,alpha)
        for a,b,offset,source,target in self.links:
            if a<=at<b:
                alpha=min(ease((at-a+1)/FADE),ease((b-at)/9))
                place(img,source,self.pos[offset-1],alpha,MATCH)
                place(img,target,self.pos[-1],alpha,MATCH)
        for a,b,offset,bounds,style,before in self.marks:
            if a<=at<b:
                pos=self.prev.pos[offset] if before else self.pos[offset-1]
                x0,y0,_,_=box(self.panels[offset-1].mask,pos)
                x,y,r,d=bounds
                scale=pos[-1]
                left,right=round(x0+x*scale)-2,round(x0+r*scale)+2
                bottom=round(y0+d*scale)+4
                top=bottom if style=="underline" else round(y0+y*scale)-3
                mask=Image.new("L",img.size)
                t=ease((at-a+1)/8)
                ImageDraw.Draw(mask).line((left,bottom,round(left+t*(right-left)),
                           round(bottom+t*(top-bottom))),round(ease((b-at)/8)*255),4)
                img.paste("#c35021",(0,0,960,720),mask)
        return img

    def changes(self):
        diagram=None
        for at in self.frames():
            if at in self.draws:
                diagram=figure(self.unit,self.film,self.cue,self.draws[at],[])
            yield at,self.render(at,diagram)


def schedule(u,film,timing):
    stages=[]
    for i,row in enumerate(timing):
        try:
            stage=Stage(u,film,i,row,stages[-1] if stages else None)
        except Exception as error:
            error.add_note(f"Check u{u}-{film['slug']}.{i+1}")
            raise
        stages.append(stage)
    return stages
