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
SHAPES = {f"{{{SVG}}}{name}" for name in ("svg", "desc", "path", "text", "circle", "polygon", "rect")}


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
        self.boards = {}
        self.challenge_reviews = []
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
        if tag == "a" and self.current == "challenge" and "?at=" in a.get("href", ""):
            self.challenge_reviews.append(urlsplit(a["href"]))
        if tag == "video":
            require(self.current not in self.videos, f"Repeated player in {self.path}#{self.current}")
            require(re.fullmatch(r"\.\./media/u\d\d(?:-[a-z]+)?\.mp4", a["data-file"]), "Invalid video path")
            self.videos[self.current] = Path(a["data-file"]).stem
            require(a.get("poster") == f"../assets/boards/{self.videos[self.current]}-start.webp",
                    f"Missing video poster in {self.path}#{self.current}")
            self.seeks[self.current] = []
        if tag == "img" and a.get("class") == "board":
            self.boards[self.current] = a["src"]
        if tag == "template" and a.get("class") == "vtt":
            self.capturing = True
            self.tracks[self.current] = ""
        if "data-ms" in a:
            self.seeks[self.current].append((int(a["data-ms"]), int(a["data-stop"])))
        if "data-demonstration" in a:
            self.demos.append(a["data-demonstration"])
        if tag == "form":
            self.forms[a["id"]] = float(a["data-correct"])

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
        cmd = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,start_time",
               "-of", "json", str(ROOT / "media" / f"{key}.mp4")]
        streams = json.loads(subprocess.check_output(cmd))["streams"]
        require(len(streams) == 1 and streams[0]["codec_type"] == "video", f"Expected silent video for {key}")
        require(float(streams[0]["start_time"]) == 0 and round(float(streams[0]["duration"]) * 1000) == duration,
                f"Video timeline mismatch for {key}")
    return len(cues)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--media", action="store_true", help="Check MP4 streams and duration using ffprobe")
    args = cli.parse_args()
    check_files()
    units = json.loads(read(ROOT / "source" / "units.json"))
    films = json.loads(read(ROOT / "source" / "films.json"))
    require([u["number"] for u in units] == list(range(1, 15)), "Expected units 1 to 14")
    pages = {path: Page(path) for path in [ROOT / "index.html", *(ROOT / "pages").glob("*.html")]}
    require(len(pages) == 15, "Unexpected page count")
    for page in pages.values():
        page.check_links(pages)
    clips, questions, diagrams, captions = set(), 0, 0, 0
    for unit in units:
        key = f"u{unit['number']:02}"
        page = pages[ROOT / "pages" / f"{key}.html"]
        articles = ["slide-" + item for item in unit["order"]]
        articles += ["check-1", "check-2", "check-3", "slide-worked", "guided", "challenge"]
        articles += [f"topic-{n+1}" for n in range(len(unit["notes"]))]
        require(page.articles == articles, f"Activity list mismatch for {key}")
        expected = [s["demo"] for s in unit["notes"] if "demo" in s]
        require(page.demos == expected, f"Diagram mismatch for {key}")
        diagrams += len(page.demos)
        answers = [unit["questions"][k] for k in unit["order"] if k in unit["questions"]]
        answers += [q for group in unit["checks"] + [unit["guided"]] for q in group["parts"]]
        answers.append(unit["challenge"])
        require(list(page.forms.values()) == [q["answer"] for q in answers], f"Answer mismatch for {key}")
        questions += len(page.forms)
        expected = [s for s in unit["order"] if s not in unit["questions"]] + ["worked"]
        suffix = {"1": "-overview", "3": "", "5": "-summary"}
        require(page.videos == {"slide-" + s: key + suffix.get(s, "-" + s) for s in expected},
                f"Animation links out of order in {key}")
        review = unit["challenge"]["review"]
        target = "slide-" + review["slide"]
        labels = [cue["label"] for cue in films[page.videos[target]]["cues"]]
        require(labels.count(review["cue"]) == 1 and len(page.challenge_reviews) == 1,
                f"Expected one timed challenge review in {key}")
        link = page.challenge_reviews[0]
        start = page.seeks[target][labels.index(review["cue"])][0]
        require(link.path == page.path.name and link.fragment == target and round(float(link.query[3:])*1000) == start,
                f"Rebuild the challenge review link in {key}")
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
    require((len(clips), questions, diagrams) == (133, 196, 16), "Unexpected course totals")
    print(f"{len(units)} units, {len(clips)} animations, {captions} cues, {questions} questions, {diagrams} diagrams")


if __name__ == "__main__":
    main()
