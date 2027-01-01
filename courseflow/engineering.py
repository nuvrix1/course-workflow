"""Optional engineering course outline, activity bar and lesson navigation."""

from html import escape

from .catalog import KINDS, STAGES

STYLES = ("engineering.css", "engineering-player.css", "engineering-practice.css")


def footer(course, prefix):
    title = escape(course.data["title"])
    disclaimer = course.data.get("disclaimer")
    notice = f"<span>{escape(disclaimer)}</span>" if disclaimer else ""
    return (
        f'<footer><a href="{prefix}index.html">{title}</a>{notice}'
        f'<a href="{prefix}CREDITS.txt">Credits and licenses</a></footer>'
    )


def stages(course, unit, prefix=""):
    links = [
        f'<a data-to="{kind}" href="{prefix}{unit[kind]}.html">{KINDS[kind]}</a>'
        for kind in STAGES
    ]
    if "notes" in unit:
        links.append(f'<a data-to="notes" href="{prefix}{unit["notes"]}.html">Notes</a>')
    for aid in unit.get("practice", []):
        title = escape(course.activities[aid]["title"])
        links.append(f'<a data-to="practice" href="{prefix}{aid}.html">{title}</a>')
    return links


def outline(course):
    rows = [
        '<main id="main" class="home" tabindex="-1">',
        f'<h1>{escape(course.data["title"])}</h1>',
        '<div class="toolbar">',
        '<button type="button" data-expand>Expand sections</button>',
        '<button type="button" data-collapse>Close sections</button>',
        '</div><div id="catalog">',
    ]
    for i, section in enumerate(course.data["sections"]):
        rows.append(
            f'<details class="section" id="section-{section["id"]}"{" open" if i == 0 else ""}>'
            f'<summary>{escape(section["title"])}</summary><div>'
        )
        for unit in section["units"]:
            n = course.unit_numbers[unit["id"]]
            rows.append(
                f'<details class="unit" id="unit-{unit["id"]}"{" open" if n == 1 else ""}>'
                f'<summary class="unit-title-row">{n}. {escape(unit["title"])}</summary>'
                f'<nav aria-label="Unit {n}">{"".join(stages(course, unit, "pages/"))}</nav></details>'
            )
        rows.append("</div></details>")
    rows.append("</div>")
    if "studyNotice" in course.data:
        rows.append(f'<p class="study-notice">{escape(course.data["studyNotice"])}</p>')
    return "".join(rows) + "</main>"


def activity_bar(course, aid, links, *, paper=False):
    unit = course.owners[aid][-1]
    nav = []
    prefix = "../pages/" if paper else ""
    for kind, link in links:
        current = ' aria-current="page"' if link == aid and not paper else ""
        name = course.activities[link]["title"] if kind == "practice" else KINDS[kind]
        nav.append(f'<a data-to="{kind}" href="{prefix}{link}.html"{current}>{escape(name)}</a>')
    bar = (
        '<div class="activity-bar"><nav class="switch" aria-label="Unit activities">'
        f'<div class="stages"><a class="unit-title" href="../index.html#unit-{unit["id"]}">'
        f'Unit {course.unit_numbers[unit["id"]]}</a> {" / ".join(nav)}</div>'
    )
    if paper:
        return bar + "</nav></div>"
    menu = []
    for section in course.data["sections"]:
        menu.append(f'<section><h2>{escape(section["title"])}</h2>')
        for item in section["units"]:
            n = course.unit_numbers[item["id"]]
            menu.append(f'<div><b>Unit {n}</b> {" / ".join(stages(course, item))}</div>')
        menu.append("</section>")
    return (
        bar + '<details class="switcher"><summary aria-label="Assignments"></summary>'
        '<div id="assignments"><a href="../index.html">Home</a>'
        f'<a class="print-link" href="../print/{aid}.html">Print Assignment View</a>'
        + "".join(menu)
        + '</div></details></nav><button type="button" class="link" aria-controls="slides" '
        'aria-expanded="false" data-menu>Menu</button></div>'
    )


def print_tools(aid, slides):
    answers = ""
    if any(slide.get("parts") for slide in slides):
        answers = '<label><input type="checkbox" id="answers"> Include answers</label>'
    return (
        f'<div id="print-tools"><a href="../pages/{aid}.html" id="return">Return to activity</a>'
        f'{answers}<button type="button" id="print">Print</button></div>'
    )


def sequence(course, aid, slide, number, pair):
    prev, nxt = pair
    role = course.kinds[aid]
    kind = "Slide" if role in ("prelecture", "notes") else "Problem"
    title = escape(slide["title"])

    def button(dest, label):
        if not dest:
            if label == "Prev":
                return '<button class="button" disabled>Prev</button>'
            return '<a class="button" href="../index.html">Home</a>'
        other, sid = dest
        href = (f"{other}.html" if other != aid else "") + f"#slide-{sid}"
        if label == "Next" and other != aid:
            label = KINDS[course.kinds[other]]
            if course.owners[other][-1] != course.owners[aid][-1]:
                label = "Unit " + str(course.unit_numbers[course.owners[other][-1]["id"]])
        return f'<a class="button" href="{href}">{label}</a>'

    return (
        '<nav class="lesson-nav" aria-label="Lesson navigation">'
        f'<span>{kind} {number} <b>{title}</b></span>'
        + button(prev, "Prev")
        + button(nxt, "Next")
        + "</nav>"
    )


def sidebar(role, aid, menu):
    lecture = role in ("prelecture", "notes")
    title = "List of Slides" if lecture else "Problems"
    paper = "" if lecture else f'<a class="print-link" href="../print/{aid}.html">Print Assignment View</a>'
    return (
        f'<div id="slides" role="navigation" aria-label="{title}"><div class="menu-head"><h2>{title}</h2>'
        '<button type="button" class="link" data-close aria-label="Close menu">×</button></div>'
        f'{paper}<ol>{"".join(menu)}</ol></div>'
    )
