"""Check the offline course against its editable sources. Use --media for ffprobe."""
import argparse
import json
import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SVG = "http://www.w3.org/2000/svg"
SHAPES = {f"{{{SVG}}}{name}" for name in ("svg", "title", "desc", "polyline", "text", "circle", "polygon", "rect")}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return path.read_text(encoding="utf-8")


def check_files():
    font = ROOT / "assets" / "nunito.woff2"
    require(font.read_bytes().startswith(b"wOF2") and font.with_name("nunito-OFL.txt").is_file(),
            "Missing local typeface or license")
    for name in ("index.html", "LICENSE", "LICENSE-content.txt", "assets", "media", "pages", "source"):
        root = ROOT / name
        require(root.exists() and not root.is_symlink(), f"Missing or linked {name}")
        for folder, dirs, files in os.walk(root):
            if Path(folder) == ROOT / "source" and "node_modules" in dirs:
                dirs.remove("node_modules")  # Local build tools are not distributed.
            for item in dirs + files:
                p = Path(folder) / item
                require(not p.is_symlink(), f"Linked file or directory: {p}")
    for path in (ROOT / "assets").rglob("*"):
        if path.suffix in (".css", ".js"):
            text = read(path).replace(f'xmlns="{SVG}"', "")
            if path == ROOT / "assets" / "course.css":
                text = text.replace('url("nunito.woff2")', "")
            require(not re.search(r"\b(?:https?|wss?)://|['\"]//|@import\b|\burl\s*\(", text, re.I),
                    f"Unexpected resource reference in {path}")
        if path.suffix == ".svg":
            text = read(path)
            require("<!" not in text and "<?" not in text, f"Unexpected XML declaration in {path}")
            for element in ElementTree.fromstring(text).iter():
                require(element.tag in SHAPES, f"Unexpected SVG element in {path}")
                for attr, val in element.items():
                    require(not attr.startswith(("on", "{")) and attr not in ("href", "style", "src")
                            and not re.search(r"url\s*\(", val, re.I), f"Unsafe SVG attribute in {path}")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids, self.urls, self.articles, self.demos = set(), [], [], []
        self.videos, self.tracks, self.seeks, self.forms = {}, {}, {}, {}
        self.boards, self.figures = {}, set()
        self.current = None
        self.capturing = False
        self.feed(read(path))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            require(a["id"] not in self.ids, f"Duplicate ID {a['id']} in {self.path}")
            self.ids.add(a["id"])
        require(tag not in ("base", "iframe", "object", "embed", "style")
                and not {"srcset", "http-equiv", "style"}.intersection(a), f"Unexpected markup in {self.path}")
        for name in ("href", "src", "poster", "data-file", "action", "formaction"):
            if name in a:
                self.urls.append(a[name])
        if tag == "article":
            self.current = a["id"]
            self.articles.append(self.current)
        if tag == "video":
            require(self.current not in self.videos, f"Repeated player in {self.path}#{self.current}")
            require(re.fullmatch(r"\.\./media/u\d\d(?:-[a-z]+)?\.mp4", a["data-file"]), "Invalid video path")
            self.videos[self.current] = Path(a["data-file"]).stem
            require(a.get("poster") == f"../assets/boards/{self.videos[self.current]}-start.webp",
                    f"Missing video poster in {self.path}#{self.current}")
            self.seeks[self.current] = []
        if tag == "img" and a.get("class") == "board":
            self.boards[self.current] = a["src"]
        if tag == "img" and a.get("class") == "figure":
            require(a.get("alt") and re.fullmatch(r"\.\./assets/figures/u\d\d-[a-z0-9_-]+\.svg", a["src"]),
                    f"Missing diagram or description in {self.path}")
            self.figures.add(Path(a["src"]).name)
        if tag == "template" and a.get("class") == "vtt":
            self.capturing = True
            self.tracks[self.current] = ""
        if "data-ms" in a:
            self.seeks[self.current].append((int(a["data-ms"]), int(a["data-stop"])))
        if "data-experiment" in a:
            self.demos.append(a["data-experiment"])
        if tag == "form":
            self.forms[a["id"]] = (float(a["data-correct"]), float(a["data-tolerance"]))

    def handle_endtag(self, tag):
        if tag == "template":
            self.capturing = False

    def handle_data(self, text):
        if self.capturing:
            self.tracks[self.current] += text

    def check_links(self, pages):
        for url in self.urls:
            info = urlsplit(url)
            name = unquote(info.path)
            error = f"Invalid link in {self.path.name}: {url}"
            require(not info.scheme and not info.netloc and not name.startswith("/") and "\\" not in name, error)
            dest = (self.path.parent / name).resolve() if name else self.path
            require(dest.is_relative_to(ROOT) and dest.is_file(), error)
            require(dest in pages or dest.relative_to(ROOT).parts[0] in
                    ("assets", "media", "LICENSE", "LICENSE-content.txt"), error)
            fragment = unquote(info.fragment)
            if fragment:
                require(dest in pages and fragment in pages[dest].ids, error)
            if info.query:
                require(re.fullmatch(r"at=\d+(?:\.\d+)?", info.query) and dest in pages, error)
                seek = round(float(info.query[3:]) * 1000)
                require(any(seek == start for start, _ in pages[dest].seeks.get(fragment, [])), error)


def milliseconds(stamp):
    require(re.fullmatch(r"\d\d:[0-5]\d:[0-5]\d\.\d{3}", stamp), f"Invalid caption time {stamp}")
    h, m, s, ms = map(int, re.split("[:.]", stamp))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def check_clip(page, slide, film, probe):
    key = page.videos[slide]
    timing = json.loads(read(ROOT / "source" / "timings" / f"{key}.json"))
    duration = timing["duration_ms"]
    seeks = page.seeks[slide]
    require(len(seeks) == len(film["cues"]) == len(timing["stages"]), f"Missing steps for {key}")
    for (start, stop), stage in zip(seeks, timing["stages"]):
        require(start == stage["start_ms"] and 0 <= start < stop < stage["end_ms"] <= duration,
                f"Invalid transcript step in {key}")
    text = read(ROOT / "media" / f"{key}.vtt")
    require(text == page.tracks.get(slide), f"Rebuild embedded captions for {key}")
    header, *cues = text.strip().split("\n\n")
    require(header == "WEBVTT" and cues, f"Missing captions for {key}")
    previous = 0
    for cue in cues:
        times, _, words = cue.partition("\n")
        start, end = map(milliseconds, times.split(" --> "))
        require(previous <= start < end <= duration and words.strip(), f"Invalid cue in {key}: {times}")
        previous = end
    if probe:
        cmd = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,start_time,duration,width,height",
               "-of", "json", str(ROOT / "media" / f"{key}.mp4")]
        streams = json.loads(subprocess.check_output(cmd))["streams"]
        require(len(streams) == 1 and streams[0]["codec_type"] == "video" and streams[0]["codec_name"] == "h264", f"Expected silent video for {key}")
        require((streams[0]["width"], streams[0]["height"]) == (960, 720), f"Wrong resolution for {key}")
        require(float(streams[0]["start_time"]) == 0 and round(float(streams[0]["duration"]) * 1000) == duration,
                f"Video timeline mismatch for {key}")
    return len(cues)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--media", action="store_true", help="Check MP4 streams and duration using ffprobe")
    args = cli.parse_args()
    check_files()
    def data(name):
        return json.loads(read(ROOT / "source" / f"{name}.json"))

    units = data("notes")
    films, exercises, challenges = data("films"), data("exercises"), data("challenges")
    keys = [f"u{n:02}" for n in range(1, 12)]
    require(list(units) == list(exercises) == list(challenges) == keys, "Expected 11 units in order")
    pages = {path: Page(path) for path in [ROOT / "index.html", *(ROOT / "pages").glob("*.html")]}
    require(len(pages) == 12, "Unexpected page count")
    for page in pages.values():
        page.check_links(pages)
    clips, figures, demos = set(), set(), set()
    questions = captions = 0
    for key, unit in units.items():
        page = pages[ROOT / "pages" / f"{key}.html"]
        practice = exercises[key]
        parts = practice["questions"]
        order = [slug for topic in unit["notes"] for slug in topic["clips"]]
        articles, answers = [], {}
        for slug in order:
            articles.append("slide-" + slug)
            qid = "q-" + slug
            if qid in parts:
                articles.append("slide-" + qid)
                answers[qid] = parts[qid]
        for i, group in enumerate(practice["checks"], 1):
            articles.append(f"check-{i}")
            answers.update({f"check-{i}-{j}": q for j, q in enumerate(group["parts"], 1)})
        articles += ["slide-worked", "slide-example"]
        for i, group in enumerate(practice["guided"], 1):
            articles.append(f"guided-{i}")
            answers.update({f"step-{i}-{j}": q for j, q in enumerate(group["parts"], 1)})
        articles.append("challenge")
        answers.update({f"try-{j}": q for j, q in enumerate(challenges[key]["parts"], 1)})
        articles += [f"topic-{n+1}" for n in range(len(unit["notes"]))]
        require(articles == page.articles, f"Activity list mismatch for {key}")
        require(list(answers) == list(page.forms), f"Question order mismatch for {key}")
        for field, q in answers.items():
            correct, tolerance = page.forms[field]
            require((correct, tolerance) == (q["answer"], q.get("tolerance", 0)),
                    f"Answer mismatch in {key}#{field}")
            if "choices" in q:
                require(0 <= correct < len(q["choices"]) == len(q["feedback"]),
                        f"Invalid choices in {key}#{field}")
            else:
                require(tolerance > 0, f"Missing numeric tolerance in {key}#{field}")
                for mistake in q.get("mistakes", []):
                    require(abs(mistake["value"] - correct) > tolerance + mistake["radius"],
                            f"Feedback overlaps the correct answer in {key}#{field}")
        expected = [demo for note in unit["notes"] for demo in note.get("experiments", [])]
        expected += [p["demo"] for q in answers.values() for p in q.get("checks", []) if "demo" in p]
        expected += ["normal" for g in practice["guided"] if g.get("normal_table")]
        require(sorted(page.demos) == sorted(expected), f"Experiment mismatch for {key}")
        demos.update(page.demos)
        figures.update(page.figures)
        questions += len(page.forms)
        expected = order + ["worked", "example"]
        require(page.videos == {"slide-" + s: key + "-" + s for s in expected},
                f"Animation links out of order in {key}")
        require(page.boards == {s: f"../assets/boards/{k}-end.webp" for s, k in page.videos.items()},
                f"Wrong printable board in {key}")
        for slide, name in page.videos.items():
            require(name in films and name not in clips and name.split("-")[0] == key, f"Wrong clip {name}")
            clips.add(name)
            captions += check_clip(page, slide, films[name], args.media)
    require(clips == set(films), "Unreferenced board animation")
    expected = {name + ext for name in clips for ext in (".mp4", ".vtt")}
    require({p.name for p in (ROOT / "media").iterdir()} == expected, "Unexpected files in media/")
    boards = ROOT / "assets" / "boards"
    expected = {f"{name}-{frame}.webp" for name in clips for frame in ("start", "end")}
    require({p.name for p in boards.iterdir()} == expected, "Missing or unexpected board images")
    for image in boards.iterdir():
        raw = image.read_bytes()
        require(raw.startswith(b"RIFF") and raw[8:12] == b"WEBP" and len(raw) == int.from_bytes(raw[4:8], "little")+8,
                f"Invalid board image {image}")
    require({p.name for p in (ROOT / "assets" / "figures").iterdir()} == figures, "Unused exercise figures")
    require((len(clips), questions, len(figures), len(demos)) == (127, 316, 164, 41), "Unexpected course totals")
    print(f"{len(units)} units, {len(clips)} animations, {captions} captions, {questions} questions, "
          f"{len(figures)} diagrams, {len(demos)} interactive experiments")


if __name__ == "__main__":
    main()
