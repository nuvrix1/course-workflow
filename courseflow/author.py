"""Optional author-side constructors. They emit the same inert JSON as a text editor."""

import json

from .common import save, slug


def text(x, y, value, size=32, color="ink", **style):
    return dict(type="text", at=[x, y], text=value, size=size, color=color, **style)


def formula(x, y, value, size=40, color="ink"):
    return {"type": "math", "at": [x, y], "text": value, "size": size, "color": color}


def line(x, y, x2, y2, color="ink", width=4, *, arrow=False, **style):
    return dict(
        type="arrow" if arrow else "line", at=[x, y], to=[x2, y2], color=color, width=width, **style
    )


def box(x, y, w, h, fill="none", color="ink", width=3):
    return {
        "type": "box",
        "at": [x, y],
        "size": [w, h],
        "fill": fill,
        "color": color,
        "width": width,
    }


def circle(x, y, r=8, color="blue", *, data=False, **style):
    return dict(type="dot" if data else "circle", at=[x, y], r=r, color=color, **style)


def path(points, color="blue", width=5, *, data=False, **style):
    return dict(type="curve" if data else "path", points=points, color=color, width=width, **style)


def scene(alt, items, start=None, **options):
    return {"alt": alt, "items": items, **({"start": start.split()} if start else {}), **options}


def cue(key, label, say, *events, **options):
    return dict(id=key, label=label, say=say, events=list(events), **options)


def event(at, show="", *, trace="", mark="", hide="", move=None, focus="", **options):
    actions = {
        k: v.split()
        for k, v in {
            "show": show,
            "trace": trace,
            "mark": mark,
            "hide": hide,
            "focus": focus,
        }.items()
        if v
    }
    if move:
        actions["move"] = move
    return {"at": at, **actions, **options}


def film(key, title, diagram, *cues, **options):
    return dict(id=key, title=title, kind="film", scene=diagram, cues=list(cues), **options)


def reading(key, title, *body, **options):
    return dict(id=key, title=title, kind="reading", body=list(body), **options)


def problem(key, title, *parts, **options):
    return dict(id=key, title=title, kind="problem", parts=list(parts), **options)


def part(key, prompt, fields, solution, **options):
    return dict(id=key, prompt=prompt, fields=fields, solution=solution, **options)


def field(name, kind, label, answer=None, **options):
    if answer is not None:
        options["key"] = answer
    return dict(id=name, type=kind, label=label, **options)


def review(target, label):
    return {"target": target, "label": label}


def activity(root, key, title, *slides, solve=0):
    data = {"title": title, "slides": list(slides), "solve": solve}
    return save(
        root / "activities" / f"{slug(key)}.json",
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
    )
