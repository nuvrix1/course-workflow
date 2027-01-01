"""Audit a built site from bytes, independently of the source project."""

import json
import posixpath
import re
import wave
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import parse_qs, unquote, urlsplit

from .common import file_hash, inside, load, plain, require, slug
from .timeline import vtt

MANIFEST = "courseflow.json"
PUBLIC_NAME = re.compile(
    r"(?:index\.html|outline\.csv|LICENSE\.txt|CREDITS\.txt|(?:pages|print)/[a-z0-9-]+\.html|"
    r"media/[a-z0-9-]+\.(?:vtt|wav)|figures/[a-z0-9-]+\.png|"
    r"assets/(?:(?:units|calculator|core|lab|player|practice)\.js|course\.css|models\.(?:js|css)|"
    r"engineering(?:-player|-practice)?\.css|nunito\.woff2|OFL\.txt))"
)


def check_public_credit(text, field):
    """Reject common private references without echoing their values in build logs."""
    plain(text, field)
    require(
        not re.search(
            r"""(?i)(?:\bfile:/|(?:^|[\s(<\["'])(?:[a-z]:[\\/]|(?:~|\.{1,2})?[/\\]\S)|"""
            r"https?://[^\s/?#]+@|[\u202a-\u202e\u2066-\u2069])",
            unquote(text),
        ),
        f"Remove private paths, credentials or hidden formatting from {field}",
    )


def inventory(root):
    """Refuse links, unmanaged files, unexpected directories and damaged output."""
    require(root.is_dir() and not root.is_symlink(), "Use a generated site directory")
    record = load(inside(root, MANIFEST))
    require(
        isinstance(record, dict)
        and set(record) == {"format", "id", "edition", "files"}
        and record["format"] == "courseflow-1",
        "Unrecognized site manifest",
    )
    slug(record["id"])
    slug(record["edition"])
    files = record["files"]
    require(isinstance(files, dict) and "index.html" in files, "Incomplete site manifest")
    actual = set()
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        require(not path.is_symlink(), f"Link in output {name}")
        if path.is_dir():
            require(
                name in ("assets", "media", "pages", "print", "figures"), "Extra site directory"
            )
            continue
        require(path.is_file(), f"Unexpected file type {name}")
        if name != MANIFEST:
            require(PUBLIC_NAME.fullmatch(name) and name in files, f"Unmanaged site file {name}")
            require(file_hash(path) == files[name], f"Site file changed outside the build — {name}")
            actual.add(name)
    require(actual == set(files), "Some generated site files are missing")
    return record


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.films, self.questions, self.vtt, self.audio = (
            set(),
            [],
            [],
            [],
            [],
            [],
        )
        self.fields = self.slides = 0
        self.inline = False
        self.csp = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        require(not any(k.startswith("on") for k in a), "Inline event handler in learner page")
        if tag == "meta" and a.get("http-equiv") == "Content-Security-Policy":
            self.csp = "default-src 'none'" in a.get("content", "")
        if tag == "script":
            require("src" in a, "Unexpected inline script")
        if tag == "img":
            require(a.get("alt"), "Missing alternative text")
        if tag == "track":
            self.vtt.append(a["src"])
        if tag == "audio":
            self.audio.append(a["src"])
        if "id" in a:
            require(a["id"] not in self.ids, f"Duplicate anchor {a['id']}")
            self.ids.add(a["id"])
        if "data-slide" in a:
            self.slides += 1
        if "data-question" in a:
            self.questions.append(a["id"])
        if "data-kind" in a:
            self.fields += 1
        if "data-film" in a:
            self.films.append(json.loads(a["data-film"]))
        if "data-fields" in a:
            json.loads(a["data-fields"])
        for prop in ("href", "src"):
            if prop in a:
                self.links.append(a[prop])


def audit_film(film, track, audio=None):
    duration = film["duration"]
    previous, words, intervals = 0, [], []
    for cue in film["cues"]:
        require(previous == cue["t"] <= cue["speechEnd"] <= cue["end"], "Broken passage clock")
        require(len(cue["words"]) == len(cue["say"].split()), "Word timing count differs")
        require(
            cue["words"] == sorted(set(cue["words"]))
            and cue["words"][0] >= cue["t"]
            and cue["words"][-1] < cue["speechEnd"],
            "Word alignment outside speech",
        )
        words.extend(cue["words"])
        previous = cue["end"]
        if cue["predict"]:
            require(cue["end"] - cue["speechEnd"] >= 5000, "Short prediction hold")
            intervals.append((cue["end"] - 5000, cue["end"]))
    require(previous == duration, "Wrong final duration")
    previous = 0
    for a, b, content in film["captions"]:
        require(previous <= a < b <= duration and len(content.splitlines()) <= 2, "Caption overlap")
        previous = b
    transcript = " ".join(c["say"] for c in film["cues"])
    printed = " ".join(c[2].replace("\n", " ") for c in film["captions"])
    require(
        printed == transcript and vtt(film["captions"]) == track.read_text(encoding="utf-8"),
        "Track, transcript and embedded captions must agree",
    )
    starts = set(words)
    for e in film["events"]:
        require(e["t"] in starts and e["t"] + e["ms"] <= duration, "Reveal misses its spoken word")
        for begin, end in intervals:
            require(e["t"] >= end or e["t"] + e["ms"] <= begin, "Motion in a prediction hold")
    if audio:
        with wave.open(str(audio), "rb") as f:
            require(
                (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes())
                == (1, 2, 24000, duration * 24),
                "Recording duration or format differs",
            )
            require(
                audio.stat().st_size == 44 + duration * 48, "Unexpected WAV metadata or truncation"
            )
            for begin, end in intervals:
                f.setpos(begin * 24)
                require(not any(f.readframes((end - begin) * 24)), "Audible prediction hold")
            for cue in film["cues"]:
                f.setpos(cue["t"] * 24)
                require(
                    any(f.readframes((cue["speechEnd"] - cue["t"]) * 24)), "Silent spoken passage"
                )


def page_summary(root, name, files):
    p = Page()
    p.feed((root / name).read_text(encoding="utf-8"))
    p.close()
    require(p.csp, f"Missing content policy in {name}")
    stats = Counter(pages=1)
    media, cues = {}, {}
    if name.startswith("pages/"):
        stats.update(activities=1, questions=len(p.questions), slides=p.slides, fields=p.fields)
        aid = name.rsplit("/", 1)[1][:-5]
        if p.audio:
            require(len(p.films) == len(p.vtt) == len(p.audio), "Missing audio or captions")
        for i, film in enumerate(p.films):
            base = film["base"]
            require(base.startswith(aid + "--"), "Unexpected media path")
            anchor = "slide-" + base.removeprefix(aid + "--")
            cues[anchor] = [c["id"] for c in film["cues"]]
            vtt_name = f"media/{base}.vtt"
            require(vtt_name in files, f"Missing {vtt_name}")
            media[vtt_name] = files[vtt_name]
            wave_name = f"media/{base}.wav"
            if p.audio:
                require(
                    p.vtt[i] == "../" + vtt_name
                    and p.audio[i] == "../" + wave_name
                    and wave_name in files,
                    "Mismatched media references",
                )
                media[wave_name] = files[wave_name]
            audit_film(film, root / vtt_name, root / wave_name if p.audio else None)
            stats.update(
                films=1,
                cues=len(film["cues"]),
                events=len(film["events"]),
                captions=len(film["captions"]),
                voiced=int(bool(p.audio)),
            )
    return {
        "sha256": files[name],
        "media": media,
        "cues": cues,
        "ids": sorted(p.ids),
        "links": p.links,
        "groups": [p.questions, p.fields, p.slides],
        "stats": dict(stats),
    }


def check_site(root, *, checked=None, previous=None, summaries=None):
    """The standalone checker always reads the complete site from disk."""
    data = checked or inventory(root)
    files = data["files"]
    require("CREDITS.txt" in files, "Missing CREDITS.txt")
    check_public_credit(inside(root, "CREDITS.txt").read_text(encoding="utf-8"), "CREDITS.txt")
    anchors, links, groups, media = {}, [], {}, set()
    cues = {}
    totals = Counter()
    for name in files:
        if not name.endswith(".html"):
            continue
        p = (previous or {}).get(name)
        if (
            not isinstance(p, dict)
            or "cues" not in p
            or p.get("sha256") != files[name]
            or not all(k in files and files[k] == v for k, v in p.get("media", {}).items())
        ):
            p = page_summary(root, name, files)
        if summaries is not None:
            summaries[name] = p
        media.update(p["media"])
        anchors[name] = set(p["ids"])
        cues[name] = p["cues"]
        totals.update(p["stats"])
        for value in p["links"]:
            url = urlsplit(value)
            require(
                not url.scheme
                and not url.netloc
                and not url.path.startswith("/")
                and "\\\\" not in value
                and "%" not in url.path,
                f"Nonlocal link in {name}",
            )
            dest = (
                posixpath.normpath(posixpath.join(posixpath.dirname(name), url.path))
                if url.path
                else name
            )
            require(dest in files, f"Missing target {value} from {name}")
            cue = parse_qs(url.query, keep_blank_values=True).get("cue")
            if url.fragment or cue:
                links.append((name, dest, url.fragment, cue))
        if name != "index.html":
            groups[name] = p["groups"]
    require({k for k in files if k.startswith("media/")} == media, "Unreferenced media file")
    for name, dest, anchor, cue in links:
        require(anchor in anchors.get(dest, ()), f"Missing anchor {dest}#{anchor} from {name}")
        if cue:
            require(
                len(cue) == 1 and cue[0] in cues[dest].get(anchor, ()),
                f"Missing or ambiguous review cue for {dest}#{anchor} from {name}",
            )
    for name, group in groups.items():
        other = ("pages/" if name.startswith("print/") else "print/") + name.split("/")[1]
        require(group == groups.get(other), f"Print coverage differs for {name}")
    return dict(totals)
