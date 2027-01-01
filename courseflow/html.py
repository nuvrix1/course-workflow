"""Generate semantic, static HTML. JavaScript enhances navigation and assessment."""

from html import escape
from urllib.parse import urlencode

from . import engineering
from .boards import axes_svg, board
from .catalog import KINDS
from .common import digest, scene_for_digest, serial
from .mathtext import rich

SCRIPTS = ("calculator", "core", "player", "practice", "lab")


def attr(value):
    return escape(serial(value))


def format_time(ms):
    return f"{ms // 60000}:{ms // 1000 % 60:02}"


def document(course, title, main, aid="", font=False, *, paper=False):
    c = course.data
    prefix = "../" if aid else ""
    styles = layout = ""
    if course.engineering:
        layout = ' data-layout="engineering"'
        styles = "".join(
            f'<link rel="stylesheet" href="{prefix}assets/{name}">'
            for name in engineering.STYLES
        )
        main += engineering.footer(course, prefix)
    scripts = ("units", *SCRIPTS) if aid else ("units", "core")
    if aid and not paper and "model" in course.activities[aid]:
        scripts += ("models",)
        styles += f'<link rel="stylesheet" href="{prefix}assets/models.css">'
    if paper:
        scripts = ("core", "calculator", "lab") if course.engineering else ("calculator", "lab")
    js = "".join(f'<script defer src="{prefix}assets/{name}.js"></script>' for name in scripts)
    face = ""
    if font:
        face = (
            f"<style>@font-face{{font-family:Nunito;font-style:normal;font-weight:200 1000;"
            f'src:url({prefix}assets/nunito.woff2) format("woff2");font-display:swap}}</style>'
        )
    return f"""<!doctype html>
<html lang="{c.get("language", "en")}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self'; font-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · {escape(c["title"])}</title>
<link rel="stylesheet" href="{prefix}assets/course.css">{styles}
{face}{js}
</head>
<body data-course="{c["id"]}" data-edition="{c["edition"]}" data-activity="{aid}"{layout}>
<a class="skip" href="#main">Skip to content</a>
<div id="storage-error" hidden>Storage is unavailable. Keep a copy of your work before leaving this page.</div>
{main}
</body></html>
"""


def unit_links(unit):
    for role in KINDS:
        if role in unit:
            for link in unit[role] if role == "practice" else [unit[role]]:
                yield role, link


def outline(course, times, font):
    if course.engineering:
        return document(course, "Course outline", engineering.outline(course), font=font)
    parts = [
        '<main class="outline" id="main"><div class="displaybar">',
        '<button class="link" data-expand>Expand sections</button>',
        '<button class="link" data-collapse>Close sections</button>',
        f"<h1>{escape(course.data['title'])}</h1></div>",
    ]
    n = 0
    for i, section in enumerate(course.data["sections"]):
        parts.append(
            f'<details class="section" id="section-{section["id"]}" {"open" if i == 0 else ""}>'
            f"<summary>{escape(section['title'])}</summary>"
        )
        for u in section["units"]:
            n += 1
            parts.append(
                f'<details class="unit" id="unit-{u["id"]}" {"open" if n == 1 else ""}>'
                f'<summary>Unit {n} &nbsp; {escape(u["title"])}</summary><div class="entries">'
            )
            for kind, aid in unit_links(u):
                data = course.activities[aid]
                duration = format_time(times[aid]) if times.get(aid) else ""
                parts.append(
                    f'<div class="entry"><span class="role {kind}">{KINDS[kind]}</span>'
                    f'<a href="pages/{aid}.html">{escape(data["title"])}</a>'
                    f'<span class="duration">{duration}</span></div>'
                )
            parts.append("</div></details>")
        parts.append("</details>")
    parts.append('<footer class="displaybar"><a href="CREDITS.txt">Credits and licenses</a></footer>')
    parts.append("</main>")
    return document(course, "Course outline", "".join(parts), font=font)


def figure(name, paths, data, *, paper=False):
    if not name:
        return ""
    if paper:
        return f'<img class="enlarge" src="../{paths[name]}" alt="{escape(data[name]["alt"])}">'
    return (
        f'<button type="button" class="enlarge" aria-label="Enlarge figure">'
        f'<img src="../{paths[name]}" alt="{escape(data[name]["alt"])}"></button>'
    )


def control(f, part_id):
    fid, kind = f["id"], f["type"]
    name = f"{part_id}:{fid}"
    legend = rich(f["label"])
    unit = f'<span class="unit-label">{rich(f["unit"])}</span>' if "unit" in f else ""
    if kind in ("choice", "multi"):
        input_type = "radio" if kind == "choice" else "checkbox"
        options = "".join(
            f'<label class="option"><input type="{input_type}" name="{name}" '
            f'value="{k}"><span>{rich(v)}</span></label>'
            for k, v in f["choices"].items()
        )
        content = f"<legend>{legend}</legend>{options}"
    elif kind == "select":
        options = "".join(
            f'<option value="{k}">{escape(v)}</option>' for k, v in f["choices"].items()
        )
        content = (
            f'<label>{legend} <select name="{name}"><option value="">—</option>'
            f"{options}</select></label>"
        )
    elif kind in ("number", "complex", "short"):
        content = (
            f'<label class="entry-field"><span>{legend}</span>'
            f'<input type="text" spellcheck="false" name="{name}" '
            f'maxlength="256" autocapitalize="off">{unit}</label>'
        )
    else:
        drawing = ""
        if kind == "sketch":
            drawing = (
                '<div class="sketch"><canvas width="800" height="360" aria-label="Sketch pad">'
                "Describe the sketch in the text field.</canvas>"
                '<button type="button" data-undo>Undo stroke</button></div>'
            )
            legend += " (drawing or description)"
        content = (
            f'<label>{legend}<textarea rows="3" name="{name}" maxlength="12000"></textarea></label>'
        )
        if kind == "sketch":
            content = drawing + content
    return (
        f'<fieldset data-field="{fid}" data-kind="{kind}">{content}'
        '<span class="verdict"></span></fieldset>'
    )


def history_templates(fields):
    """Prepare authored math for reuse in submitted answers and diagnostics."""
    strings = set()
    for field in fields:
        for name in ("label", "unit", "feedback", "rubric"):
            if name in field:
                strings.add(field[name])
        for name in ("choices", "errors"):
            strings.update(field.get(name, {}).values())
    return "".join(
        f'<template data-history-text="{escape(value)}">{rich(value)}</template>'
        for value in sorted(strings) if r"\(" in value
    )


def solution_content(part):
    rubric = "".join(
        f"<p><strong>{rich(f['label'])}.</strong> {rich(f['rubric'])}</p>"
        for f in part["fields"]
        if "rubric" in f
    )
    paragraphs = part["solution"].replace("\r\n", "\n").split("\n\n")
    return rubric + "".join(f"<p>{rich(p)}</p>" for p in paragraphs if p.strip())


def review_link(ref, course, aid, pid):
    key, slide, *detail = ref["target"].split("/")
    params = {"back": aid, "part": pid}
    anchor = "slide-" + slide
    if detail:
        target = next(s for s in course.activities[key]["slides"] if s["id"] == slide)
        if target["kind"] == "film":
            params["cue"] = detail[0]
        else:
            anchor = "part-" + detail[0]
    query = escape(urlencode(params))
    return f'<a href="{key}.html?{query}#{anchor}">{rich(ref["label"])}</a>'


def question(course, aid, slide, part, position, total, paths):
    pid = part["id"]
    title = f'<span class="part-label">{position}.</span> ' if total > 1 else ""
    hint = ""
    if part.get("review") or part.get("hint"):
        reviews = " ".join(review_link(ref, course, aid, pid) for ref in part.get("review", []))
        hint = (
            f'<details class="hint"><summary>Hint</summary><div>{rich(part.get("hint", ""))}'
            f'<div class="review-links">{reviews}</div></div></details>'
        )
    help_text = ""
    if any(f["type"] in ("number", "complex") for f in part["fields"]):
        help_text = (
            '<details class="entry-help"><summary>Input format</summary>'
            "<p>Use the units shown. Enter a number or expression such as "
            "<code>3/4</code>, <code>2^3</code> or <code>sqrt(2)</code>. "
            "Use <code>i</code> or <code>j</code> for the imaginary unit.</p></details>"
        )
    notes = (
        (
            f'<details class="note"><summary id="note-{pid}">{rich(part["note"])}</summary>'
            f'<textarea aria-labelledby="note-{pid}" rows="3" maxlength="12000"></textarea>'
            "</details>"
        )
        if "note" in part
        else ""
    )
    inputs = "".join(control(f, pid) for f in part["fields"])
    referenced = [slide, part, *slide.get("scene", {}).get("items", {}).values()]
    diagram = [
        (paths[item["figure"]], course.figures[item["figure"]]["alt"])
        for item in referenced
        if "figure" in item
    ]
    revision = digest(
        [
            part.get("revision"),
            part["fields"],
            part["prompt"],
            slide.get("body"),
            scene_for_digest(slide.get("scene")),
            slide.get("figure"),
            part.get("figure"),
            diagram,
        ]
    )[:20]
    return f"""
<form class="question" id="part-{pid}" data-question data-version="{revision}"
      data-aliases="{attr(part.get("aliases", []))}" data-fields="{attr(part["fields"])}"
      autocomplete="off" tabindex="-1">
<div class="question-prompt">{title}{rich(part["prompt"])}</div>
{figure(part.get("figure"), paths, course.figures)}
{inputs}{help_text}{notes}
<div class="response-actions"><button class="submit" type="submit">Submit</button>
{hint}<button type="button" class="link reveal" aria-expanded="false">Show solution</button></div>
<details class="history" data-feedback hidden>
<summary>Your submissions</summary><div role="tablist" aria-label="Attempts"></div>
<div role="tabpanel" tabindex="0"></div></details>
<div class="solution" data-solution hidden>{solution_content(part)}
{figure(part.get("solutionFigure"), paths, course.figures)}</div>
<details class="previous" hidden><summary>Earlier version</summary><div></div></details>
{history_templates(part["fields"])}
</form>"""


def lab_content(lab):
    controls = "".join(
        f"<label>{escape(c['label'])} <output></output>"
        f'<input type="range" aria-label="{escape(c["label"])}" name="{c["id"]}" min="{c["min"]}" '
        f'max="{c["max"]}" step="{c["step"]}" value="{c["value"]}"></label>'
        for c in lab["controls"]
    )
    readings = "".join(
        f"<div>{rich(c['label'])} <span data-reading></span></div>" for c in lab.get("readings", [])
    )
    lines = "".join(
        f'<span class="legend series-{i % 4}">{rich(c["label"])}</span>'
        for i, c in enumerate(lab["curves"])
    )
    return (
        f'<div class="lab" data-lab="{attr(lab)}"><div class="ranges">{controls}</div>'
        f'<div class="readings">{readings}</div>'
        f'<svg viewBox="0 0 960 590" class="board" role="img" aria-label="'
        f'{escape(lab["y"][0])} against {escape(lab["x"][0])}">'
        + axes_svg({**lab, "area": [135, 48, 730, 445]})
        + f'<g class="curves"></g></svg><div class="legends">{lines}</div>'
        '<details class="lab-data"><summary>Values</summary><table></table></details></div>'
    )


def film_content(slide, timeline, base, voiced, paths, *, engineering=False, navigation=""):
    player_id = slide["id"]
    poster = board(slide["scene"], paths)
    final = board(slide["scene"], paths, mode="final", events=timeline["events"])
    audio = (
        (
            f'<audio preload="none" controls src="../media/{base}.wav">'
            f'<track kind="captions" label="Captions" src="../media/{base}.vtt"></audio>'
        )
        if voiced
        else ""
    )

    def passage(c):
        link = f'<a data-cue="{c["id"]}" href="?at={c["t"] / 1000:g}#slide-{player_id}"'
        at, label, words = format_time(c["t"]), escape(c["label"]), escape(c["say"])
        if engineering:
            return (
                f'<li>{link} aria-label="Seek to {at}, {label}">{at}</a>'
                f"<div><strong>{label}</strong><p>{words}</p></div></li>"
            )
        return f"<li>{link}>{at} &nbsp; {label}</a><p>{words}</p></li>"

    lines = "".join(passage(c) for c in timeline["cues"])
    end = format_time(timeline["duration"])
    if engineering:
        end = f"<span>{end}</span>"
    volume = '<button type="button" class="sound" aria-label="Mute"></button>' if voiced else ""
    return f"""
<div class="film" data-film="{attr(timeline)}"{" data-engineering" if engineering else ""}>
<div class="player" role="group" aria-label="{escape(slide["title"])}">
<div class="screen">{poster}<div class="caption"><span></span></div>
<button type="button" class="start" aria-label="Play {escape(slide["title"])}"></button></div>
{audio}
<div class="controls">
<input class="seek" type="range" min="0" max="{timeline["duration"]}" value="0" step="1" aria-label="Seek">
<button type="button" class="play" aria-label="Play"></button>{volume}
<span class="clock"><span>0:00</span> / {end}</span>
<button type="button" class="speed" aria-label="Playback speed">1×</button>
<button type="button" class="cc" aria-label="Captions" aria-pressed="true">CC</button>
<button type="button" class="full" aria-label="Fullscreen"></button></div>
<p class="media-error" hidden>Audio could not play. Open the transcript or try the local server.</p>
</div>
{navigation}<div class="lesson-settings">
<label><input type="checkbox" class="pause-idea"> Pause after each idea</label>
<details class="transcript"><summary>Transcript</summary><ol>{lines}</ol></details></div>
<div class="print-board">{final}</div>
</div>"""


def part_links(slide):
    if len(slide.get("parts", [])) < 2:
        return ""
    return (
        '<div class="part-links">'
        + " ".join(
            f'<a href="#part-{p["id"]}" aria-label="Part {i}">{i}</a>'
            for i, p in enumerate(slide["parts"], 1)
        )
        + "</div>"
    )


def menu_row(slide, paths, number, stage=None):
    sid, kind = slide["id"], slide["kind"]
    thumb, parts = "", ""
    if kind == "film":
        thumb = f'<span class="thumbnail">{board(slide["scene"], paths, mode="thumb")}</span>'
    if kind == "problem":
        thumb = '<span class="thumbnail question-mark" aria-hidden="true">?</span>'
        if stage == "prelecture":
            thumb = '<span class="thumbnail"><span class="question-mark" aria-hidden="true">Q</span></span>'
        if not stage:
            parts = part_links(slide)
    if kind == "lab":
        thumb = '<span class="thumbnail mode-label">Lab</span>'
    if stage and stage not in ("prelecture", "notes"):
        thumb = f'<span class="problem-number">Problem {number}</span>'
    optional = "<small>Optional</small>" if slide.get("optional") else ""
    return (
        f'<li data-row="{sid}"><a class="step" href="#slide-{sid}">{thumb}'
        f"<span>{escape(slide['title'])}{optional}</span></a>{parts}</li>"
    )


def route_map(course):
    """Ordinary Next never detours through optional or shared work twice."""
    path = list(course.path())
    result = {}
    for i, (key, sid) in enumerate(path):
        result[key, sid] = (path[i - 1] if i else None, path[i + 1] if i + 1 < len(path) else None)
    for aid, activity in course.activities.items():
        last = None
        for slide in activity["slides"]:
            sid = slide["id"]
            if (aid, sid) not in result:
                result[aid, sid] = (last, None)
            if not slide.get("optional"):
                last = (aid, sid)
        ahead = None
        for slide in reversed(activity["slides"]):
            sid = slide["id"]
            back, forward = result[aid, sid]
            result[aid, sid] = (back, forward or ahead)
            if not slide.get("optional"):
                ahead = (aid, sid)
    return result


def path_link(aid, pair, label):
    if pair:
        dest, sid = pair
        href = (f"{dest}.html" if dest != aid else "") + f"#slide-{sid}"
        return f'<a class="button" href="{href}">{label}</a>'
    if label == "Next":
        return '<a class="button" href="../index.html">Outline</a>'
    return ""


def activity_links(course, aid):
    unit = course.owners[aid][-1]
    if course.engineering:
        return engineering.activity_bar(course, aid, unit_links(unit))
    links = [
        (
            f'<a class="unit-title" href="../index.html#unit-{unit["id"]}">'
            f"Unit {course.unit_numbers[unit['id']]}</a>"
        )
    ]
    for kind, link in unit_links(unit):
        current = ' aria-current="page"' if aid == link else ""
        title = KINDS[kind] if kind != "practice" else course.activities[link]["title"]
        links.append(f'<a href="{link}.html"{current}>{escape(title)}</a>')
    return (
        '<div class="activity-bar"><nav aria-label="Unit activities">'
        + " / ".join(links)
        + '</nav><details class="switcher"><summary aria-label="Choose unit"></summary>'
        '<div><a href="../index.html">Course outline</a>' + "</div></details></div>"
    )


def paper_part(part, n, paths, course):
    answer = []
    for f in part["fields"]:
        choices = ""
        if "choices" in f:
            choices = " ".join(f"□ {rich(v)}" for v in f["choices"].values())
        space = "large" if f["type"] in ("written", "sketch") else "small"
        answer.append(
            f'<p class="blank {space}" data-kind="{f["type"]}">'
            f"{rich(f['label'])} {choices} {rich(f.get('unit', ''))}</p>"
        )
    if course.engineering:
        image = figure(part.get("solutionFigure"), paths, course.figures, paper=True)
        answer.append(f'<div class="answer"><b>Solution</b>{solution_content(part)}{image}</div>')
    return (
        f'<div id="part-{part["id"]}" data-question><div class="question-prompt">'
        f"{n}. {rich(part['prompt'])}</div>{figure(part.get('figure'), paths, course.figures, paper=True)}"
        + "".join(answer)
        + "</div>"
    )


def activity(course, aid, media, paths, routes, font, *, paper=False):
    info = course.activities[aid]
    role = course.kinds[aid]
    eng = course.engineering and not paper
    stacked = eng and role == "notes" and not media
    title = escape(course.owners[aid][-1]["title"] if course.engineering else info["title"])
    bar = activity_links(course, aid) if not paper else ""
    contents, menu = [], []
    heading = "Slides" if role in ("prelecture", "notes") else "Problems"
    for n, slide in enumerate(info["slides"], 1):
        sid = slide["id"]
        mode = slide["kind"]
        sequence = ""
        if eng and not stacked:
            sequence = engineering.sequence(course, aid, slide, n, routes[aid, sid])
        optional = " data-practice" if slide.get("optional") else ""
        guided = " data-guided" if slide.get("guided") else ""
        contents.append(
            f'<article data-slide id="slide-{sid}" data-aliases="{attr(slide.get("aliases", []))}"'
            f'{optional}{guided} tabindex="-1">'
            f'<div class="tabline"><h2>{escape(slide["title"])}</h2></div>'
        )
        if eng:
            contents.append(part_links(slide))
        if "body" in slide:
            intro = "".join(f"<p>{rich(p)}</p>" for p in slide["body"])
            contents.append(f'<div class="problem-base-question">{intro}</div>')
        contents.append(figure(slide.get("figure"), paths, course.figures, paper=paper))
        if mode == "film":
            film = media[sid]
            if paper:
                for cue in film["timeline"]["cues"]:
                    events = [e for e in film["timeline"]["events"] if e["t"] < cue["end"]]
                    contents.append(
                        '<section class="paper-passage">'
                        + board(slide["scene"], paths, mode="final", events=events)
                        + f"<h3>{escape(cue['label'])}</h3><p>{escape(cue['say'])}</p></section>"
                    )
            else:
                contents.append(
                    film_content(
                        slide, film["timeline"], film["base"], film["voiced"], paths,
                        engineering=eng, navigation=sequence,
                    )
                )
        elif "scene" in slide:
            art = board(slide["scene"], paths, mode="still")
            contents.append(
                art
                if paper
                else f'<button type="button" class="enlarge" aria-label="Enlarge diagram">{art}</button>'
            )
        if mode == "lab":
            contents.append(lab_content(slide["lab"]))
        if mode == "problem":
            for i, part in enumerate(slide["parts"], 1):
                if paper:
                    contents.append(paper_part(part, i, paths, course))
                else:
                    contents.append(
                        question(course, aid, slide, part, i, len(slide["parts"]), paths)
                    )
        if eng:
            if mode != "film":
                contents.append(sequence)
            menu.append(menu_row(slide, paths, n, role))
        elif not paper:
            prev, nxt = routes[aid, sid]
            contents.append(
                '<nav class="lesson-nav" aria-label="Lesson navigation">'
                + path_link(aid, prev, "Previous")
                + '<span class="spacer"></span>'
                + path_link(aid, nxt, "Next")
                + "</nav>"
            )
            menu.append(menu_row(slide, paths, n))
        contents.append("</article>")
    if course.engineering and paper:
        links = unit_links(course.owners[aid][-1])
        content = f"""<main id="main" class="paper" data-stage="{role}">
{engineering.activity_bar(course, aid, links, paper=True)}
{engineering.print_tools(aid, info["slides"])}
<h1 class="heading"><span class="role {role}">{KINDS[role]}</span><i>{title}</i></h1>
<div class="canvas">{"".join(contents)}</div></main>"""
        return document(course, info["title"], content, aid, font, paper=True)
    if eng:
        notes = " data-notes" if stacked else ""
        if "model" in info:
            contents.append(f'<div data-model-unit="{info["model"]}"></div>')
        content = f"""<main id="main" class="layout" data-stage="{role}"{notes}>
<div class="content">{bar}
<h1 class="heading"><span class="role {role}">{KINDS[role]}</span><i>{title}</i></h1>
<a class="back" hidden>Return to question</a>
<div class="canvas">{"".join(contents)}</div></div>
{engineering.sidebar(role, aid, menu)}
<dialog class="zoom"><button type="button" aria-label="Close diagram">×</button><div></div></dialog>
</main>"""
        return document(course, info["title"], content, aid, font)
    closed = (
        ""
        if paper
        else f"""
<aside id="slides" aria-label="{heading}">
<div class="menu-head">{heading}<button class="link" data-close>Close</button></div>
<ol>{"".join(menu)}</ol></aside>
<dialog class="zoom"><button type="button">Close</button><div></div></dialog>"""
    )
    tools = (
        ""
        if paper
        else (
            f'<div class="top-tools"><a href="../print/{aid}.html">Print view</a>'
            f'<button class="link" aria-controls="slides" aria-expanded="false" data-menu>{heading}</button></div>'
        )
    )
    back = '<a class="back button" hidden>Return to problem</a>' if not paper else ""
    content = f"""<main id="main" class="{"paper" if paper else "layout"}"><div class="content">
{bar}<div class="heading"><span class="role {role}">{KINDS[role]}</span><h1>{title}</h1>{tools}</div>
{back}<div class="canvas">{"".join(contents)}</div></div>{closed}</main>"""
    return document(course, info["title"], content, aid, font, paper=paper)
