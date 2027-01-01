"""Draw the progressive 4:3 lecture board. Cue art is in the four topic modules."""
from functools import lru_cache
import importlib
import re
import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.mathtext import MathTextParser
from PIL import Image, ImageChops, ImageDraw, ImageFont
from pathlib import Path
import json

BOARDS = json.loads(Path(__file__).with_name("formulas.json").read_text(encoding="utf-8"))

mpl.rcParams.update({"savefig.transparent":True,"mathtext.fontset":"stix","font.family":"STIXGeneral"})
FONT = Path(mpl.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"
POINT = 300 / 72
MARGIN = 25
MATH = MathTextParser("path")


@lru_cache(maxsize=128)
def text_font(size, bold=False):
    face = FONT.with_name("DejaVuSans-Bold.ttf") if bold else FONT
    return ImageFont.truetype(str(face), size)


@lru_cache(maxsize=128)
def math_panel(math):
    """Give italic letters, accents and deep subscripts space beyond the layout box."""
    width, height, depth, _, _ = MATH.parse(math, dpi=72)
    w = round(width * POINT) + 2*MARGIN
    h = round(height * POINT) + 2*MARGIN
    fig = Figure(figsize=(w/300, h/300), dpi=300, facecolor="none")
    canvas = FigureCanvasAgg(fig)
    fig.text(MARGIN/w, (MARGIN+depth*POINT)/h, math, color="#101018")
    canvas.draw()
    piece = Image.frombytes("RGBA", canvas.get_width_height(), canvas.buffer_rgba())
    x1, y1, x2, y2 = piece.getbbox()
    if min(x1, y1, piece.width-x2, piece.height-y2) < 2:
        raise ValueError(f"Formula touches the rendering boundary in {math}")
    return piece


def through_operator(piece, start):
    """Leave the operator visible so the first term cannot look like a final answer."""
    alpha = piece.getchannel("A")
    occupied = False
    for x in range(max(0,start),piece.width):
        if alpha.crop((x,0,x+1,piece.height)).getbbox():
            occupied = True
        elif occupied:
            piece.paste((0,0,0,0), (x,0,piece.width,piece.height))
            return
    raise ValueError("No space after the operator")


def partial_expression(piece, math, count, shown, split_sum):
    """Mask only future terms, in the coordinates of the complete equation."""
    glyphs = MATH.parse(math, dpi=72).glyphs
    size = max(g[1] for g in glyphs)
    if split_sum:
        # Use the size of the equality, since stretched brackets can be
        # larger. Skip unary signs, fractions and delays inside e.g. u(t-2).
        rhs, size = next(((i+1, pt) for i,(_,pt,code,_,_) in enumerate(glyphs)
                          if chr(code) == "="), (0, size))
        depth = 0
        for i, (_,pt,code,x,_) in enumerate(glyphs[rhs:]):
            ch = chr(code)
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif i and depth == 0 and pt == size and ch in "+−":
                through_operator(piece, MARGIN+round(x*POINT))
                return
        raise ValueError(f"Missing plus sign or subtraction in {math}")

    main = [(chr(code), MARGIN+round(x*POINT)) for _,pt,code,x,_ in glyphs if pt == size]
    symbols = "⇒" if count == 2 and r"\Rightarrow" in math else "=≈"
    boundaries = [x for ch,x in main if ch in symbols]
    if r"\;" in math and r"\leftrightarrow" not in math:
        # In staged expressions, a small space marks the next term
        # (e.g. an integrand or a resistor drop on a trip around a loop).
        for match in re.finditer(r"\\;", math):
            n = len(MATH.parse(math[:match.start()]+"$", dpi=72).glyphs)
            boundaries.append(MARGIN+round(glyphs[n][3]*POINT))
        boundaries = sorted(set(boundaries))
    elif not boundaries:
        boundaries = [x for ch,x in main if ch in "<>≤≥↔⟷"]
    if len(boundaries) < count-1:
        raise ValueError(f"Missing relation in {math}")
    boundary = boundaries[shown-count]
    alpha = piece.getchannel("A")
    # Italic letters can extend past the next glyph's origin and into
    # the left bearing of a relation such as ≤.
    columns = [x for x in range(max(0,boundary-8),boundary+6)
               if not alpha.crop((x,0,x+1,piece.height)).getbbox()]
    if not columns:
        raise ValueError(f"No space before the next term in {math}")
    piece.paste((0,0,0,0), (columns[len(columns)//2],0,piece.width,piece.height))


@lru_cache(maxsize=256)
def typeset(text, visible=None, steps=(), split_sum=False):
    # Normalize the shorthand accepted by KaTeX to Matplotlib's braced syntax.
    formula = BOARDS.get(text)
    if formula is None:
        label = Image.new("RGB", (960, 80), "white")
        ImageDraw.Draw(label).text((480,40),text,font=text_font(30),
                                   anchor="mm",fill="#121b27")
        return label
    formula = re.sub(r"\\mathrm (\w)",r"\\mathrm{\1}",formula)
    formula = re.sub(r"\\t?frac(\d)(\\pi|[a-z0-9])",r"\\frac{\1}{\2}",formula)
    formula = re.sub(r"\\t?frac(\d)",r"\\frac{\1}",formula)
    formula = re.sub(r"\\sqrt(\d)",r"\\sqrt{\1}",formula)
    formula = formula.replace(r"\tfrac",r"\frac").replace(r"\le ",r"\leq ")
    formula = formula.replace(r"\bigl","").replace(r"\bigr","")
    formula = formula.replace(r"\implies",r"\Rightarrow").replace(r"\frac t2",r"\frac{t}{2}").replace(r"\le4",r"\leq 4")
    # Lay out the complete expression even if its numerical result is still
    # hidden. A new equality must never move the terms already on screen.
    pieces = []
    parts = formula.split(r"\qquad")
    if not steps:
        steps = (1,) * len(parts)
    shown = sum(steps) if visible is None else visible
    for index,(part, count) in enumerate(zip(parts, steps, strict=True)):
        math = '$'+part.strip()+'$'
        piece = math_panel(math).copy()
        box = piece.getbbox()
        if (shown == 0 and index and part.strip().startswith(("+","-"))
                and "=" not in part and "=" in parts[index-1]):
            through_operator(piece,0)
        elif shown <= 0:
            piece = Image.new("RGBA", piece.size)
        elif shown < count:
            partial_expression(piece, math, count, shown, split_sum)
        pieces.append(piece.crop(box))
        shown -= count
    gap = 54
    width = sum(part.width for part in pieces) + gap * (len(pieces)-1)
    height = max(part.height for part in pieces)
    img = Image.new("RGBA", (width, height))
    x = 0
    for part in pieces:
        img.alpha_composite(part, (x, (height-part.height)//2))
        x += part.width + gap
    ratio = min(80/height, 884/width, .95)
    return img.resize((round(width*ratio), round(height*ratio)), Image.Resampling.LANCZOS)


def equation(cue, visible=None):
    return typeset(cue["board"], visible if "board_parts" in cue else None,
                   tuple(cue.get("board_steps", ())), cue.get("split_sum", False))


def layout(cues, step):
    """Centers and scales for the completed work in the top 132 pixels."""
    count = cues[step].get("retain", 0)
    if not count:
        return [(480, 66, 1.)]
    if count not in (1, 2) or step < count or count > 1 + cues[step-1].get("retain", 0):
        raise ValueError(f"Missing prior equation for {cues[step]['label']}")
    prior, current = cues[step-count:step], cues[step]
    old = [equation(c) for c in prior]
    new = equation(current)
    if any(p.mode != "RGBA" for p in [*old, new]):
        raise ValueError(f"Only typeset equations can be paired in {current['label']}")
    left = max(p.width for p in old)
    right = new.width
    gap = max(84, min(156, (884-left-right)//2))
    scale = min(1., (884-gap)/(left+right))
    if count == 1 and scale < .88:
        # Stagger wide equations vertically instead of shrinking their indices.
        scale = min(1., 106/(old[0].height+new.height))
        return [(max(310, 38+left*scale/2), 60-new.height*scale/2, scale),
                (min(650, 922-right*scale/2), 72+old[0].height*scale/2, scale)]
    if count == 2:
        scale = min(scale, 104/sum(p.height for p in old))
    x = 480-(gap+right*scale)/2
    result = (480+(gap+left*scale)/2, 66, scale)
    if count == 1:
        return [(x, 66, scale), result]
    return [(x, 60-old[1].height*scale/2, scale),
            (x, 72+old[0].height*scale/2, scale), result]


def place(img, panel, position, opacity=1.):
    if not opacity:
        return
    x, y, scale = position
    if scale != 1:
        size = (round(panel.width*scale), round(panel.height*scale))
        panel = panel.resize(size, Image.Resampling.LANCZOS)
    xy = (round(x)-panel.width//2, round(y)-panel.height//2)
    mask = panel.getchannel("A") if panel.mode == "RGBA" else None
    if opacity != 1.:
        mask = (mask or Image.new("L",panel.size,255)).point(lambda x: x*opacity)
    img.paste(panel,xy,mask)


def tinted(panel, offset, accents):
    """Link a substitution to its source without disturbing the other ink."""
    for source, boxes, strength in accents:
        if offset in (source,0):
            box = tuple(boxes[:4] if offset else boxes[4:])
            panel = panel.copy()
            part = panel.crop(box)
            blue = Image.new("RGBA", part.size, "#0069ae")
            blue.putalpha(part.getchannel("A"))
            panel.paste(Image.blend(part,blue,strength), box)
    return panel


def reveal(cue, visible, ink):
    panel = equation(cue, visible)
    if ink >= 1:
        return panel
    if panel.mode == "RGB":
        return Image.blend(Image.new("RGB",panel.size,"white"),panel,ink)
    # Blend only coverage. Blending RGB as well creates dark letter edges.
    old = (equation(cue, visible-1).getchannel("A") if visible > 1
           else Image.new("L",panel.size))
    panel = panel.copy()
    panel.putalpha(Image.blend(old,panel.getchannel("A"),ink))
    return panel


def draw_equations(img, cues, step, visible, slide, effects=None):
    cue = cues[step]
    positions = layout(cues, step)
    count = len(positions)-1
    ink, remaining, accents, moving = effects or (1., float(slide == 0), (), True)
    if step and remaining:
        old = layout(cues, step-1)
        keep = count if moving else 0
        for j, pos in enumerate(old, -len(old)):
            if j < -keep:
                place(img, equation(cues[step+j]), pos, remaining)
    if count:
        before = layout(cues, step-1)
        for i in range(count):
            start = before[i-count]
            end = positions[i]
            # Separate the rows as the two inputs move into a column.
            horiz = slide if count == 1 else slide*slide*(2-slide)
            # Rows previously scaled down to fit must clear one another
            # sooner, since their widths grow as the column forms.
            lift = 5 if start[2] < end[2] else 3
            vert = slide if count == 1 else 1-(1-slide)**lift
            position = tuple(a+(b-a)*t for a,b,t in zip(start, end, (horiz,vert,vert)))
            panel = tinted(equation(cues[step-count+i]),i-count,accents)
            place(img, panel, position, 1. if moving else 1-remaining)
    if visible != 0:
        panel = tinted(reveal(cue,visible,ink),0,accents)
        pos = positions[-1]
        if cue.get("slide_pair") and slide < 1:
            first = cue.get("board_steps", [1])[0]
            x0, _, x1, _ = equation(cue, first).getbbox()
            pos = (480 + (panel.width-x0-x1)/2*(1-slide), 66, 1.)
        place(img, panel, pos)


# Pen strokes in the coordinates of the typeset expression. The first
# number selects this equation (0) or a previous one (-1, -2). Keeping
# marks local lets the same motion follow a panel in either board layout.
STROKES = {
    "node_denominators": [(-1, 12, 57, 65, 57), (-1, 293, 54, 345, 54)],
    "mesh_outer": [(-2, 0, 39, 45, 39), (-1, 0, 39, 45, 39)],
    "mesh_shared": [(-2, 95, 39, 234, 39), (-1, 95, 39, 234, 39)],
    "exponentials": [(-1, 257, 40, 321, 40), (-1, 441, 40, 505, 40)],
    "product_rule": [(-1, 0, 57, 86, 57)],
    "common_factor": [(0, 30, 34, 78, -2), (0, 136, 34, 184, -2)],
    "opposite_reactances": [(0, 103, 41, 182, 41), (0, 192, 41, 272, 41)],
    "combined_exponent": [(-1, 168, 53, 304, 53), (0, 0, 54, 146, 54)],
    "common_zero": [(-1, 149, 22, 207, -2), (-1, 116, 55, 174, 30)],
    "pole_at_zero": [(-1, 502, 59, 514, 59)],
    "pole_at_minus_two": [(-1, 516, 59, 584, 59)],
    "simple_pole": [(0, 99, 64, 149, 64)],
    "repeated_pole": [(0, 194, 64, 275, 64)],
}


def draw_marks(img, cues, step, slide, marks):
    positions = layout(cues, step-1 if slide == 0 else step)
    ink = Image.new("RGBA", (960*3, 132*3))
    pen = ImageDraw.Draw(ink)
    for name, length, opacity in marks:
        for offset, x0, y0, x1, y1 in STROKES[name]:
            panel = equation(cues[step+offset])
            x, y, scale = positions[offset if slide == 0 else offset-1]
            x = round(x)-round(panel.width*scale)//2
            y = round(y)-round(panel.height*scale)//2
            pen.line((3*(x+x0*scale), 3*(y+y0*scale),
                      3*(x+(x0+(x1-x0)*length)*scale), 3*(y+(y0+(y1-y0)*length)*scale)),
                     fill=(4,105,166,round(240*opacity)), width=9)
    ink = ink.resize((960,132), Image.Resampling.LANCZOS)
    img.paste(ink,(0,0),ink)


@lru_cache(maxsize=1)
def sky():
    """Fade from white to sky blue over the lower third of the board."""
    fade = Image.new("RGB", (1, 240))
    for y in range(240):
        t = y / 239
        fade.putpixel((0, y), (round(255-127*t), round(255-55*t), 255))
    return fade.resize((960, 240))


def diagram(key, lesson, step, progress):
    n = int(key[1:3])
    module = "circuit" if n<=4 else "ac" if n<=8 else "signal" if n<=11 else "systems"
    topic = importlib.import_module(module+"_boards")
    img = Image.new("RGB", (960,720), "white")
    cue = lesson["cues"][step]
    art = Image.new("RGB",(960,480),"white")
    if "art" in cue:
        from lesson_boards import draw
        draw(ImageDraw.Draw(art), cue, progress)
    else:
        topic.draw(ImageDraw.Draw(art),key,step,progress)
    # Leave the lower fifth of the movie clear for two lines of captions.
    img.paste(art.resize((884,442), Image.Resampling.LANCZOS), (38,132))
    # Multiply only the lower third to avoid a seam at the edge of the drawing.
    img.paste(ImageChops.multiply(img.crop((0, 480, 960, 720)), sky()), (0, 480))
    return img


def render_card(key, lesson, step, path, progress=1., visible=None, slide=1., marks=(),
                effects=None, art=None):
    img = art.copy() if art is not None else diagram(key,lesson,step,progress)
    draw_equations(img, lesson["cues"], step, visible, slide, effects)
    if marks:
        draw_marks(img, lesson["cues"], step, slide, marks)
    img.save(path,compress_level=1)
