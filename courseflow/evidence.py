"""Compact private review views. Never copy these records into the site."""

from .catalog import read_course
from .common import load, require, serial


def snapshot(course, *, include_text=False):
    """Keep review packets small. Detailed action data stays in the cue inspector."""
    result = {}
    for key, activity in course.activities.items():
        slides = []
        for slide in activity["slides"]:
            row = {k: slide[k] for k in ("id", "title", "kind", "optional") if k in slide}
            if include_text and "body" in slide:
                row["body"] = slide["body"]
            if "cues" in slide:
                row["ideas"] = [
                    {
                        "id": cue["id"],
                        **({"prediction": True} if cue.get("predict") else {}),
                        **({"say": cue["say"]} if include_text else {}),
                    }
                    for cue in slide["cues"]
                ]
            if "parts" in slide:
                row["tasks"] = []
                for p in slide["parts"]:
                    task = {
                        "id": p["id"],
                        "controls": [f["type"] for f in p["fields"]],
                        "review": [a["target"] for a in p.get("review", [])],
                    }
                    if include_text:
                        task["prompt"] = p["prompt"]
                        task["fields"] = [
                            {k: f[k] for k in ("label", "unit", "choices") if k in f}
                            for f in p["fields"]
                        ]
                    row["tasks"].append(task)
            slides.append(row)
        result[key] = {"title": activity["title"], "activity": course.kinds[key], "slides": slides}
    return result


def route(project, unit, *, details=False):
    course = read_course(project)
    units = {item["id"]: item for item in course.units}
    if unit is None:
        return [{"id": uid, "title": u["title"], "goal": u["goal"]} for uid, u in units.items()]
    require(unit in units, "Choose a unit from the route listing")
    u = units[unit]
    data = snapshot(course, include_text=details)
    return {
        "goal": u["goal"],
        "requires": u.get("requires", []),
        **({"notes": u["notes"]} if details and "notes" in u else {}),
        "required": [data[u[k]] for k in ("prelecture", "checkpoint", "homework")],
        "homework_shared_with": [
            owner["id"] for owner in course.owners[u["homework"]] if owner["id"] != unit
        ],
        "practice": u.get("practice", []),
    }


def audit_timeline(site, activity, slide, start=0, stop=None):
    from .checks import Page
    from .common import inside, slug

    page = Page()
    page.feed(inside(site, f"pages/{slug(activity)}.html").read_text(encoding="utf-8"))
    page.close()
    film = next((f for f in page.films if f["base"] == activity + "--" + slug(slide)), None)
    require(film, "Choose an existing narrated board")
    output = []
    for cue in film["cues"]:
        if cue["end"] < start * 1000 or (stop is not None and cue["t"] >= stop * 1000):
            continue
        actions = []
        for e in film["events"]:
            if cue["t"] <= e["t"] < cue["end"]:
                cap = next((c[0] for c in film["captions"] if c[0] <= e["t"] < c[1]), None)
                actions.append(
                    {
                        "ms": e["t"],
                        "word": cue["say"].split()[e["word"]],
                        "item": e["id"],
                        "action": e["op"],
                        "lead_ms": None if cap is None else e["t"] - cap,
                    }
                )
        output.append(
            {
                "id": cue["id"],
                "start_ms": cue["t"],
                "say": cue["say"],
                "quiet_ms": cue["end"] - cue["speechEnd"],
                "actions": actions,
            }
        )
    return output


def budget(project, cache=None):
    """Bytes bound future inputs for byte-based tokenizers, without claiming billed tokens."""
    course = read_course(project)
    text = []
    for activity in course.activities.values():
        for slide in activity["slides"]:
            text.extend(c["say"] for c in slide.get("cues", []))
    catalog_bytes = sum(len(serial(d).encode()) for d in [course.data, *course.activities.values()])
    output = {
        "authoring_utf8_bytes": catalog_bytes,
        "compact_outline_utf8_bytes": len(serial(snapshot(course)).encode()),
        "spoken_words": sum(len(t.split()) for t in text),
        "distinct_passages": len(set(text)),
        "spoken_utf8_bytes": sum(len(t.encode()) for t in text),
        "distinct_spoken_utf8_bytes": sum(len(t.encode()) for t in set(text)),
        "courseflow_model_api_tokens": 0,
    }
    if cache:
        report = load(cache / "report.json")
        output["last_build"] = {"totals": report["totals"], "wall_seconds": report["wall_seconds"]}
    return output
