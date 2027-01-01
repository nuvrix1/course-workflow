"""Validate the authoring format and resolve the course graph before rendering."""

import ast
import re
from collections import Counter
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path

from .assets import NOTE_MODELS
from .common import Problem, inside, load, plain, require, slug
from .templates import board_lesson, import_table, storyboard
from .timeline import ACTIONS, locate

KINDS = {
    "notes": "Notes",
    "prelecture": "Prelecture",
    "checkpoint": "Checkpoint",
    "homework": "Homework",
    "practice": "Practice",
}
STAGES = ("prelecture", "checkpoint", "homework")
SELF = {"written", "sketch"}


def keys(item, needed="", optional=""):
    require(isinstance(item, dict), "Expected an object")
    missing = set(needed.split()) - set(item)
    extra = set(item) - set(needed.split()) - set(optional.split())
    require(not missing, "Missing " + ", ".join(sorted(missing)))
    require(not extra, "Unknown field " + ", ".join(sorted(extra)))
    return item


def array(items, where="list", *, empty=False):
    require(isinstance(items, list) and (items or empty), f"Expected a list for {where}")
    return items


def texts(obj, names):
    for name in names.split():
        if name in obj:
            plain(obj[name], name)


def flag(obj, names):
    for name in names.split():
        if name in obj:
            require(type(obj[name]) is bool, f"Expected true or false in {name}")


def number(value, low=-1e100, high=1e100):
    require(
        type(value) in (int, float) and low <= value <= high and isfinite(value),
        f"Expected a number from {low} to {high}",
    )
    return value


def vector(values, n, low=-10000, high=10000):
    require(isinstance(values, list) and len(values) == n, f"Expected {n} coordinates")
    for x in values:
        number(x, low, high)


def add_id(seen, value):
    slug(value)
    require(value not in seen, f"Duplicate ID {value}")
    seen.add(value)


def check_title(title):
    plain(title, "title")
    require("?" not in title and "？" not in title, "Use a topic title and ask the question inside")


def lexicon(values):
    require(isinstance(values, dict), "Pronunciation overrides must be an object")
    for k, v in values.items():
        require(
            plain(k) == k.lower() and len(k.split()) == 1,
            "An override key must be a single lowercase term",
        )
        plain(v, "spoken form")


def check_expression(expr, names):
    """Validate the portable real-valued subset accepted by the lab calculator."""
    require(
        len(plain(expr)) <= 160 and re.fullmatch(r"[a-z0-9 .+*/()^-]+", expr),
        "Use lowercase names and arithmetic in a lab formula",
    )
    require(not re.search(r"\b0[box]", expr), "Use decimal numbers in a lab formula")
    formula = expr.replace("^", "**")
    try:
        root = ast.parse(formula, mode="eval")
    except SyntaxError as e:
        raise Problem(f"Check lab formula {expr}") from e
    functions = {node.func for node in ast.walk(root) if isinstance(node, ast.Call)}
    for node in ast.walk(root):
        require(
            isinstance(
                node,
                (
                    ast.Expression,
                    ast.Constant,
                    ast.BinOp,
                    ast.UnaryOp,
                    ast.UAdd,
                    ast.USub,
                    ast.Pow,
                    ast.Add,
                    ast.Sub,
                    ast.Mult,
                    ast.Div,
                    ast.Load,
                    ast.Name,
                    ast.Call,
                ),
            ),
            "Unsupported operation in lab formula",
        )
        if isinstance(node, ast.Constant):
            number(node.value)
        elif isinstance(node, ast.Call):
            require(
                isinstance(node.func, ast.Name)
                and node.func.id in {"sin", "cos", "sqrt", "abs", "exp", "log"}
                and node.col_offset == node.func.col_offset
                and len(node.args) == 1,
                "Expected a supported one-argument function",
            )
        elif isinstance(node, ast.Name) and node not in functions:
            require(node.id in names or node.id == "pi", f"Unknown variable {node.id}")


def check_axis(axis):
    require(isinstance(axis, list) and len(axis) == 4, "Use [label, low, high, step] on each axis")
    label, low, high, step = axis
    plain(label, "axis label with applicable units")
    number(low)
    number(high)
    number(step, 1e-12)
    require(0 < (high - low) / step <= 20, "Use one to twenty divisions per axis")


def check_lab(lab):
    keys(lab, "x y controls curves", "readings")
    check_axis(lab["x"])
    check_axis(lab["y"])
    names = set()
    for control in array(lab["controls"]):
        keys(control, "id label min max step value", "unit")
        name = control["id"]
        add_id(names, name)
        require(
            re.fullmatch("[a-z][a-z0-9]*", name)
            and name not in {"x", "i", "j", "pi", "e", "sin", "cos", "sqrt", "abs", "exp", "log"},
            "Use a distinct short variable name",
        )
        texts(control, "label unit")
        a, b = number(control["min"]), number(control["max"])
        number(control["step"], 1e-9, b - a)
        number(control["value"], a, b)
    for group in ("curves", "readings"):
        for item in array(lab.get(group, []), group, empty=(group == "readings")):
            keys(item, "label expr", "unit")
            texts(item, "label unit")
            check_expression(item["expr"], names | ({"x"} if group == "curves" else set()))


def check_scene(scene, figures, static):
    keys(scene, "alt items", "start axes")
    plain(scene["alt"], "diagram description")
    items = scene["items"]
    require(isinstance(items, dict) and items, "A scene needs named drawing elements")
    if "axes" in scene:
        axes = scene["axes"]
        keys(axes, "x y", "area")
        check_axis(axes["x"])
        check_axis(axes["y"])
        if "area" in axes:
            vector(axes["area"], 4, 0, 960)
            x, y, w, h = axes["area"]
            require(
                w > 0 and h > 0 and x + w <= 930 and y + h <= 500,
                "Keep axes and labels above the caption band",
            )
    for name, shape in items.items():
        slug(name)
        keys(shape, "type", "at to text size anchor color fill width dash points r figure bold")
        kind = shape["type"]
        require(
            kind
            in (
                "line",
                "arrow",
                "box",
                "circle",
                "text",
                "math",
                "path",
                "area",
                "curve",
                "dot",
                "image",
            ),
            f"Unknown shape {kind}",
        )
        for prop in ("color", "fill"):
            if prop in shape:
                require(
                    isinstance(shape[prop], str)
                    and re.fullmatch(
                        r"#[0-9a-fA-F]{6}|ink|red|blue|green|gold|gray|white|none|sky", shape[prop]
                    ),
                    f"Check the {prop} for {name}",
                )
        flag(shape, "dash bold")
        number(shape.get("width", 4), 0.25, 32)
        if kind in ("curve", "dot"):
            require("axes" in scene, "A plotted point or curve needs labeled axes")
        if kind in ("path", "area", "curve"):
            points = array(shape.get("points"), name)
            require(len(points) >= 2, f"{name} needs at least two points")
            for point in points:
                vector(point, 2)
        else:
            vector(shape.get("at"), 2)
        if kind in ("line", "arrow"):
            vector(shape.get("to"), 2)
        if kind in ("box", "image"):
            vector(shape.get("size"), 2, 1, 960)
        if kind == "image":
            require(slug(shape.get("figure")) in figures, "Missing figure")
        if kind in ("circle", "dot"):
            number(shape.get("r", 7), 1, 500)
        if kind in ("text", "math"):
            plain(shape.get("text"))
            number(shape.get("size", 32), 14, 110)
            require(shape.get("anchor", "middle") in ("start", "middle", "end"), "Unknown anchor")
        if kind in ("curve", "dot"):
            x, y = scene["axes"]["x"], scene["axes"]["y"]
            for px, py in shape.get("points", [shape.get("at")]):
                require(x[1] <= px <= x[2] and y[1] <= py <= y[2], f"{name} falls outside its axes")
    if static:
        require("start" not in scene, "Static diagrams show all their items")
    start = set()
    for name in array(scene.get("start", []), empty=True):
        add_id(start, name)
        require(name in items, f"Unknown starting item {name}")


def check_cues(slide):
    items = slide["scene"]["items"]
    ids, used = set(), set(slide["scene"].get("start", []))
    for cue in array(slide["cues"], "cues"):
        keys(cue, "id label say", "predict hold events speed pronounce")
        add_id(ids, cue["id"])
        texts(cue, "label say")
        flag(cue, "predict")
        say = cue["say"]
        require(len(say.split()) <= 85, f"Split {cue['id']} into shorter ideas")
        require(say == " ".join(say.split()), f"Use single spaces in {cue['id']}")
        number(cue.get("speed", 0.94), 0.60, 1.30)
        if "hold" in cue:
            number(cue["hold"], 5 if cue.get("predict") else 0, 120)
        lexicon(cue.get("pronounce", {}))
        for event in array(cue.get("events", []), empty=True):
            keys(event, "at", "ms answer " + " ".join(ACTIONS))
            flag(event, "answer")
            if "ms" in event:
                require(type(event["ms"]) is int, "Use integer milliseconds")
                number(event["ms"], 1, 10000)
            locate(say, event["at"])
            require(any(op in event for op in ACTIONS), "An event needs a board action")
            for op in ACTIONS:
                if op not in event:
                    continue
                targets = event[op]
                if op in ("move", "frame"):
                    require(
                        isinstance(targets, dict) and targets,
                        "Map each moving item to its coordinates",
                    )
                    for name, xy in targets.items():
                        if op == "move":
                            vector(xy, 2, -960, 960)
                        else:
                            vector(xy, 4, 0, 960)
                            x, y, w, h = xy
                            require(
                                x + w <= 960
                                and y + h <= 575
                                and w > 0
                                and h > 0
                                and items.get(name, {}).get("type") == "box",
                                "A frame needs a box and [x, y, width, height] in the drawing area",
                            )
                else:
                    array(targets, op)
                for name in targets:
                    require(slug(name) in items, f"Missing scene item {name}")
                    used.add(name)
                    if op == "trace":
                        require(
                            items[name]["type"] in ("line", "path", "curve"),
                            "Trace a line, path or curve",
                        )
    unused = sorted(set(items) - used)
    require(not unused, f"Unused scene items {unused}")
    return ids


def check_field(f):
    keys(f, "id type label", "key unit choices errors feedback abs rel rubric")
    slug(f["id"])
    texts(f, "label feedback unit")
    kind, key = f["type"], f.get("key")
    require(
        kind in ("choice", "select", "multi", "number", "complex", "short", "written", "sketch"),
        f"Unknown response type {kind}",
    )
    if kind in SELF:
        require("key" not in f, "Use a rubric for a judgment task")
        plain(f.get("rubric"), "comparison criteria")
    else:
        require("key" in f and "rubric" not in f, "Expected a checked answer key")
    if kind in ("number", "complex"):
        if kind == "complex":
            vector(key, 2, -1e100, 1e100)
        else:
            number(key)
        number(f.get("abs", 1e-6), 0)
        number(f.get("rel", 1e-6), 0, 0.5)
    else:
        require("abs" not in f and "rel" not in f, "Tolerance only applies to numeric responses")
    if kind in ("choice", "multi", "select"):
        options = f.get("choices")
        require(
            isinstance(options, dict) and len(options) >= 2, "Supply at least two named choices"
        )
        for k, v in options.items():
            slug(k)
            plain(v, "choice")
        answers = array(key) if kind == "multi" else [key]
        require(
            all(isinstance(k, str) and k in options for k in answers)
            and len(set(answers)) == len(answers),
            "Check the choice key",
        )
        require(isinstance(f.get("errors", {}), dict), "Map mistakes to feedback")
        for k, v in f.get("errors", {}).items():
            require(k in options and k not in answers, "Feedback must refer to a distractor")
            plain(v, "distractor feedback")
    else:
        require("choices" not in f and "errors" not in f, "Unexpected choices or errors")
    if kind == "short":
        for item in array(key, "accepted spellings"):
            plain(item)


def check_part(part, seen, links, figures):
    keys(
        part, "id prompt fields solution", "note hint review figure solutionFigure aliases revision"
    )
    add_id(seen, part["id"])
    for old in array(part.get("aliases", []), empty=True):
        add_id(seen, old)
    texts(part, "prompt solution note hint")
    if "revision" in part:
        slug(part["revision"])
    for prop in ("figure", "solutionFigure"):
        if prop in part:
            require(slug(part[prop]) in figures, "Missing figure")
    field_ids = set()
    for f in array(part["fields"], "fields"):
        check_field(f)
        add_id(field_ids, f["id"])
    for ref in array(part.get("review", []), empty=True):
        keys(ref, "label target")
        texts(ref, "label target")
        links.append(ref["target"])


@dataclass
class Course:
    root: Path
    data: dict
    units: list = field(default_factory=list)
    unit_numbers: dict = field(default_factory=dict)
    activities: dict = field(default_factory=dict)
    owners: dict = field(default_factory=dict)
    kinds: dict = field(default_factory=dict)
    targets: set = field(default_factory=set)
    sheets: dict = field(default_factory=dict)
    warnings: list = field(default_factory=list)

    @property
    def engineering(self):
        return self.data.get("layout") == "engineering"

    @property
    def figures(self):
        return self.data.get("figures", {})

    @property
    def lexicon(self):
        return self.data.get("pronounce", {})

    def path(self):
        """Shared required work follows its final contributing lesson."""
        for unit in self.units:
            for role in STAGES:
                aid = unit[role]
                if self.owners[aid][-1] == unit:
                    for slide in self.activities[aid]["slides"]:
                        if not slide.get("optional"):
                            yield aid, slide["id"]

    def register_units(self):
        sections, units = set(), set()
        for section in array(self.data["sections"], "sections"):
            keys(section, "id title units")
            add_id(sections, section["id"])
            check_title(section["title"])
            for unit in array(section["units"], "units"):
                keys(
                    unit, "id title goal prelecture checkpoint homework", "notes practice requires"
                )
                check_title(unit["title"])
                texts(unit, "goal")
                for prior in array(unit.get("requires", []), empty=True):
                    require(slug(prior) in units, f"Place prerequisite {prior} before {unit['id']}")
                add_id(units, unit["id"])
                self.units.append(unit)
                self.unit_numbers[unit["id"]] = len(self.units)
                for kind in KINDS:
                    if kind not in unit:
                        continue
                    links = array(unit[kind]) if kind == "practice" else [unit[kind]]
                    for key in links:
                        slug(key, "activity")
                        require(
                            self.kinds.setdefault(key, kind) == kind,
                            f"Incompatible roles for {key}",
                        )
                        owners = self.owners.setdefault(key, [])
                        require(unit not in owners, f"{key} occurs twice in one unit")
                        require(
                            not owners or kind in ("notes", "practice", "homework"),
                            f"Use a distinct {kind} per unit",
                        )
                        owners.append(unit)

    def expand_slides(self, aid, entries):
        sheets = self.sheets[aid] = []
        for item in entries:
            if not isinstance(item, dict) or not ({"bank", "storyboard"} & item.keys()):
                yield item
                continue
            require(len(item) == 1, "A CSV inclusion needs one property")
            kind, relative = next(iter(item.items()))
            require(plain(relative).endswith(".csv"), "Supply a local CSV file")
            path = inside(self.root, relative)
            sheets.append(relative)
            try:
                records = storyboard(path) if kind == "storyboard" else import_table(path)
                yield from records
            except (ValueError, UnicodeError) as exc:
                raise Problem(f"{relative} — {exc}") from exc

    def read_activity(self, aid, links):
        data = load(inside(self.root, f"activities/{aid}.json"))
        keys(data, "title slides", "solve model")
        if "model" in data:
            family = self.data.get("noteModels")
            require(
                family and self.kinds[aid] == "notes" and self.engineering,
                "Interactive models belong in engineering Notes with noteModels set",
            )
            require(type(data["model"]) is int, "Use a model number")
            number(data["model"], 1, 14 if family == "electronics" else 10)
        check_title(data["title"])
        number(data.get("solve", 0), 0, 100000)
        slides, parts, titles, counts = set(), set(), set(), Counter()
        data["slides"] = [
            board_lesson(s) for s in self.expand_slides(aid, array(data["slides"], "slides"))
        ]
        for slide in data["slides"]:
            require(isinstance(slide, dict), "Expected a slide")
            kind = slide.get("kind")
            shape = {
                "film": ("scene cues", ""),
                "reading": ("body", "scene"),
                "problem": ("parts", "scene body guided"),
                "lab": ("body lab", ""),
            }
            require(isinstance(kind, str) and kind in shape, f"Unknown slide type {kind}")
            needed, allowed = shape[kind]
            keys(slide, f"id title kind {needed}", f"optional aliases figure {allowed}")
            sid = slide["id"]
            add_id(slides, sid)
            for alias in array(slide.get("aliases", []), empty=True):
                add_id(slides, alias)
            check_title(slide["title"])
            title = slide["title"].casefold()
            require(title not in titles, f"Distinguish repeated title {slide['title']}")
            titles.add(title)
            flag(slide, "optional guided")
            if not slide.get("optional"):
                counts[kind] += 1
            if "figure" in slide:
                require(slug(slide["figure"]) in self.figures, "Unknown figure")
            if "body" in slide:
                for paragraph in array(slide["body"], "paragraphs"):
                    plain(paragraph)
            if "scene" in slide:
                check_scene(slide["scene"], self.figures, kind != "film")
            self.targets.add(f"{aid}/{sid}")
            if kind == "film":
                for cid in check_cues(slide):
                    self.targets.add(f"{aid}/{sid}/{cid}")
            elif kind == "lab":
                check_lab(slide["lab"])
            elif kind == "problem":
                require(
                    not slide.get("guided") or slide.get("optional"),
                    "Guided steps belong in optional practice",
                )
                for part in array(slide["parts"], "parts"):
                    check_part(part, parts, links, self.figures)
                    self.targets.add(f"{aid}/{sid}/{part['id']}")
        require(counts, "An activity needs a starting slide")
        role = self.kinds[aid]
        if role == "prelecture" and not (counts["film"] and counts["problem"]):
            self.warnings.append(f"{aid} — demonstrate an idea and follow it with a prediction")
        if role in ("homework", "checkpoint"):
            require(counts["problem"], f"{role} needs independent work")
        self.activities[aid] = data


def read_course(root):
    data = load(inside(root, "course.json"))
    keys(data, "schema id edition title sections",
         "pronounce figures language contentNotice layout studyNotice disclaimer noteModels")
    if "noteModels" in data:
        name = data["noteModels"]
        require(isinstance(name, str) and name in NOTE_MODELS, "Unknown Notes models")
    require(data.get("layout", "default") in ("default", "engineering"), "Unknown course layout")
    texts(data, "studyNotice disclaimer")
    require(type(data["schema"]) is int and data["schema"] == 1, "Expected schema version 1")
    slug(data["id"])
    slug(data["edition"])
    plain(data["title"], "course title")
    texts(data, "contentNotice")
    require(
        re.fullmatch("[a-z]{2,3}(-[A-Za-z0-9]{2,8})*", plain(data.get("language", "en"))),
        "Use a language tag such as en",
    )
    course = Course(root, data)
    lexicon(course.lexicon)
    require(isinstance(course.figures, dict), "Map figure IDs to image records")
    for name, fig in course.figures.items():
        slug(name)
        keys(fig, "file alt rights credit")
        texts(fig, "file alt credit")
        require(fig["rights"] in ("owned", "licensed", "public-domain"), "Confirm image rights")
        inside(root, fig["file"])
    course.register_units()
    links = []
    for aid in course.kinds:
        try:
            course.read_activity(aid, links)
        except Problem as e:
            raise Problem(f"{aid} — {e}") from e
    for link in links:
        require(link in course.targets, f"Unknown review destination {link}")
    return course
