"""Vector drawings for projection, thumbnails, problem figures and printed work."""

from html import escape
from math import atan2, cos, floor, sin

from .mathtext import math

COLORS = {
    "ink": "#151722",
    "red": "#b02229",
    "blue": "#1349a1",
    "green": "#117353",
    "gold": "#ac5c0a",
    "gray": "#536575",
    "white": "#ffffff",
    "sky": "#dbeffe",
}


def color(value):
    return COLORS.get(value, value)


def axis_area(axes):
    return axes.get("area", [135, 150, 710, 330])


def data_point(axes, p):
    x, y, w, h = axis_area(axes)
    (_, a, b, _), (_, c, d, _) = axes["x"], axes["y"]
    return round(x + w * (p[0] - a) / (b - a), 3), round(y + h * (d - p[1]) / (d - c), 3)


def label(x, y, text, size=25, anchor="middle", bold=False):
    weight = 700 if bold else 400
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" dominant-baseline="central">{escape(text)}</text>'
    )


def axes_svg(axes):
    x, y, w, h = axis_area(axes)
    lines = ['<g class="axes" fill="#172029" font-family="Arial, sans-serif">']
    for name in ("x", "y"):
        title, low, high, step = axes[name]
        for i in range(floor((high - low) / step + 1e-8) + 1):
            value = low + i * step
            point = (value - low) / (high - low)
            displayed = f"{value:.5g}" if abs(value) > 1e-10 else "0"
            if name == "x":
                px = round(x + w * point, 3)
                path = f"M{px} {y} v{h + 8}"
                text = label(px, y + h + 26, displayed, 22)
            else:
                py = round(y + h * (1 - point), 3)
                path = f"M{x - 8} {py} h{w + 8}"
                text = label(x - 15, py, displayed, 22, "end")
            lines.append(f'<path d="{path}" fill="none" stroke="#cad6e1" stroke-width="2"/>{text}')
        if name == "x":
            lines.append(label(x + w / 2, y + h + 65, title, 26))
        else:
            lines.append(
                f'<g transform="translate({x - 84} {y + h / 2}) rotate(-90)">'
                + label(0, 0, title, 26)
                + "</g>"
            )
    lines.append(
        f'<path d="M{x} {y} v{h} h{w}" fill="none" stroke="#263849" stroke-width="3"/></g>'
    )
    return "".join(lines)


def draw(shape, axes, figures):
    kind = shape["type"]
    ink = color(shape.get("color", "ink"))
    fill = color(shape.get("fill", ink if kind in ("circle", "dot", "area") else "none"))
    width = shape.get("width", 4)
    x, y = shape.get("at", [0, 0])
    if kind == "dot":
        x, y = data_point(axes, (x, y))
    dash = ' stroke-dasharray="12 9"' if shape.get("dash") else ""
    style = f'fill="{fill}" stroke="{ink}" stroke-width="{width}"{dash}'
    if kind == "text":
        return (
            f'<g fill="{ink}">'
            + label(
                x,
                y,
                shape["text"],
                shape.get("size", 32),
                shape.get("anchor", "middle"),
                shape.get("bold", False),
            )
            + "</g>"
        )
    if kind == "math":
        size = shape.get("size", 40)
        align = {"middle": "center", "start": "flex-start", "end": "flex-end"}[
            shape.get("anchor", "middle")
        ]
        x0 = x - {"center": 480, "flex-start": 0, "flex-end": 960}[align]
        return (
            f'<foreignObject x="{x0}" y="{y - 75}" width="960" height="150">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="formula" '
            f'style="color:{ink};font-size:{size}px;justify-content:{align}">'
            + math(shape["text"])
            + "</div></foreignObject>"
        )
    if kind in ("circle", "dot"):
        return f'<circle cx="{x}" cy="{y}" r="{shape.get("r", 7)}" {style}/>'
    if kind in ("box", "image"):
        w, h = shape["size"]
        bounds = f'x="{x}" y="{y}" width="{w}" height="{h}"'
        if kind == "image":
            return f'<image {bounds} href="../{figures[shape["figure"]]}"/>'
        return f"<rect {bounds} {style}/>"
    if kind in ("line", "arrow"):
        a, b = shape["to"]
        result = f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" {style}/>'
        if kind == "arrow":
            angle = atan2(b - y, a - x)
            arrow = [(a - 19 * cos(angle + r), b - 19 * sin(angle + r)) for r in (-0.43, 0.43)]
            result += (
                f'<polygon fill="{ink}" points="{a},{b} '
                + " ".join(f"{u:.2f},{v:.2f}" for u, v in arrow)
                + '"/>'
            )
        return result
    points = shape["points"]
    if kind == "curve":
        points = [data_point(axes, p) for p in points]
    joined = " ".join(f"{px},{py}" for px, py in points)
    tag = "polygon" if kind == "area" else "polyline"
    return f'<{tag} points="{joined}" {style}/>'


def board(scene, figures, *, mode="live", events=()):
    """Thumbnails only show the opening state, never the subsequent answer."""
    animated = mode == "live"
    exposed = set(scene.get("start", [])) if mode != "still" else set(scene["items"])
    offsets, frames = {}, {}
    if mode == "final":
        for action in events:
            key, op = action["id"], action["op"]
            if op in ("trace", "show"):
                exposed.add(key)
            if op == "hide":
                exposed.discard(key)
            if op == "move":
                offsets[key] = action["to"]
            if op == "frame":
                frames[key] = action["to"]
    height = 720 if mode in ("live", "thumb") else 590
    desc = (
        'aria-hidden="true"'
        if mode == "thumb"
        else f'role="img" aria-label="{escape(scene["alt"])}"'
    )
    result = [
        (
            f'<svg viewBox="0 0 960 {height}" class="board {mode}" {desc} '
            'xmlns="http://www.w3.org/2000/svg" stroke-linecap="round" stroke-linejoin="round">'
        )
    ]
    axes = scene.get("axes")
    if axes:
        result.append(axes_svg(axes))
    for key, shape in scene["items"].items():
        if key not in exposed and not animated:
            continue
        props = f'data-ink="{key}" data-start="{int(key in exposed)}"' if animated else ""
        if key in frames:
            shape = {**shape, "at": frames[key][:2], "size": frames[key][2:]}
        opacity = "" if key in exposed else 'opacity="0"'
        if key in offsets:
            a, b = offsets[key]
            props += f' transform="translate({a} {b})"'
        result.append(f"<g {props} {opacity}>{draw(shape, axes, figures)}</g>")
    result.append("</svg>")
    return "".join(result)
