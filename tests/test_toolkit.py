"""Local checks for the stand-alone inspection scripts and source packaging."""

import importlib.util
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow import __version__
from courseflow.build import compile_course
from courseflow.checks import check_site, inventory
from courseflow.common import EXAMPLES, PACKAGE, Problem, file_hash, load, write_json
from courseflow.output import archive
from tools.release import collect, listed, scan_text, verify, verify_editions

ROOT = PACKAGE.parent
SKILL = ROOT / "convert-course"


class PublicToolkit(unittest.TestCase):
    def test_cli_version_matches_package(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "courseflow", "--version"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), f"courseflow {__version__}")
        metadata = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{__version__}"', metadata.splitlines())

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def execute(self, script, *args):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / script), *args],
            cwd=self.tmp,
            check=True,
            capture_output=True,
            encoding="utf-8",
        )
        return result.stdout

    def test_cue_sheet_guide(self):
        guide = (SKILL / "references/production.md").read_text()

        def example(kind, idx=0):
            return re.findall(r"```" + kind + r"\n(.*?)\n```", guide, re.DOTALL)[idx] + "\n"

        for name, data in {
            "tiles.vtt": example("text"),
            "boards.json": example("json"),
            "tiles.timing.json": example("json", 1),
        }.items():
            (self.tmp / name).write_text(data)
        self.assertIn(
            "patterns", self.execute("cue_sheet.py", "tiles.vtt", "--start", "1", "--end", "3")
        )
        output = self.execute(
            "cue_sheet.py", "tiles.vtt", "--catalog", "boards.json", "--min-lead", "1"
        )
        self.assertIn("2.4", output)

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "lxml extra")
    def test_trace_an_edition(self):
        dest = self.tmp / "course"
        compile_course(EXAMPLES / "workbook", dest)
        outline = dest / "outline.csv"
        self.assertIn("3/3 stages", self.execute("trace_unit.py", outline))
        report = self.execute("trace_unit.py", outline, "flags", "--details")
        self.assertIn("Print match: 2 of 2", report)
        self.assertIn("parcels--signals.vtt", report)
        self.assertNotIn("Both trays have 25 flags.", report)
        opening = self.execute("trace_unit.py", outline, "flags", "--openings", "3")
        self.assertIn("pages/parcels.html#slide-signals", opening)
        self.assertIn("A scanner checks", opening)
        self.assertIn("How many parcels were eligible?", opening)
        self.assertNotIn("Imagine a separate tray", opening)

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "lxml extra")
    def test_openings_follow_assigned_order_and_stop_at_first_question(self):
        outline = self.tmp / "outline.csv"
        outline.write_text(
            "unit,title,stage,page,print\n"
            "tiles,Patterns,lesson,start.html,\n"
            "tiles,Patterns,lesson,next.html,\n"
            "pairs,Matches,lesson,end.html,\n"
        )
        (self.tmp / "start.html").write_text("""
            <section data-slide data-practice><video><track src="missing.vtt"></video></section>
            <article data-stage="notes"><video></video></article>
            <article data-stage="prelecture" id="intro">
              <video></video><template class="vtt">WEBVTT

00:00.000 --&gt; 00:03.000
Two circles

00:03.000 --&gt; 00:06.000
Two squares
</template>
              <template><form class="exercise"><legend>Hidden</legend></form></template>
            </article>""")
        (self.tmp / "next.html").write_text("""
            <form class="exercise" id="decision"><legend>Which changed?</legend>
            <input value="secret"><textarea>draft</textarea></form>""")
        (self.tmp / "end.html").write_text("<p>Read only.</p>")
        report = self.execute("trace_unit.py", outline, "--openings", "3")
        self.assertIn("start.html#intro", report)
        self.assertIn("Two circles", report)
        self.assertIn("next.html#decision  Which changed?", report)
        self.assertIn("No assigned lesson clip", report)
        for excluded in ("Two squares", "Hidden", "secret", "draft"):
            self.assertNotIn(excluded, report)

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "lxml extra")
    def test_opening_track_must_stay_in_course(self):
        course = self.tmp / "site"
        course.mkdir()
        outline = course / "outline.csv"
        outline.write_text("unit,title,stage,page,print\na,A,lesson,start.html,\n")
        (course / "start.html").write_text('<video><track src="clip.vtt"></video>')
        track = course / "clip.vtt"
        track.write_text("WEBVTT\n\n00:00.000 --> 00:02.000\nTwo tiles\n")
        self.assertIn("Two tiles", self.execute("trace_unit.py", outline, "--openings", "1"))
        target = track.rename(self.tmp / "outside.vtt")
        track.symlink_to(target)
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.execute("trace_unit.py", outline, "--openings", "1")
        self.assertIn("outside the outline directory", failure.exception.stderr)

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "lxml extra")
    def test_openings_from_engineering_index(self):
        source = self.tmp / "source"
        site = self.tmp / "site"
        shutil.copytree(EXAMPLES / "workbook", source)
        data = load(source / "course.json")
        data["layout"] = "engineering"
        write_json(source / "course.json", data)
        compile_course(source, site)
        args = ["flags", "--openings", "3"]
        index = self.execute("trace_unit.py", site / "index.html", *args)
        outline = self.execute("trace_unit.py", site / "outline.csv", *args)
        self.assertIn("A scanner checks", index)
        self.assertEqual(index.splitlines()[1:], outline.splitlines()[1:])

    @unittest.skipUnless(importlib.util.find_spec("lxml"), "lxml extra")
    def test_openings_use_only_catalog_prelectures(self):
        site = self.tmp / "site"
        site.mkdir()
        index = site / "index.html"
        template = """
            <details id="extra"><nav><a data-to="prelecture" href="other.html"></a></nav></details>
            <div id="catalog"><details id="u01"><summary>Tile pairs</summary><nav>
            <a data-to="checkpoint" href="check.html"></a>
            <a data-to="prelecture" href="{}"></a>
            <a data-to="prelecture" href="other.html"></a></nav></details></div>"""
        index.write_text(template.format("unit.html#start"))
        (site / "unit.html").write_text("""
            <article data-stage="prelecture"><video><track src="earlier.vtt"></video></article>
            <article data-stage="prelecture" id="start">
            <p class="goal">Pair two tiles.</p><video><track src="clip.vtt"></video></article>""")
        (site / "clip.vtt").write_text("WEBVTT\n\n00:00.000 --> 00:02.000\nTwo tiles\n")
        report = self.execute("trace_unit.py", index, "--openings", "1")
        for expected in ("u01  Tile pairs", "unit.html#start", "Pair two tiles.", "Two tiles"):
            self.assertIn(expected, report)
        (site / "link.html").symlink_to(index.rename(self.tmp / "outside.html"))
        for invalid in ("../outside.html", "https://example.invalid/a.html", "link.html",
                        "unit.html#missing", "clip.vtt"):
            with self.subTest(href=invalid), self.assertRaises(subprocess.CalledProcessError):
                index.write_text(template.format(invalid))
                self.execute("trace_unit.py", index, "--openings", "1")

    def test_source_archive_is_reproducible(self):
        files = collect(ROOT)
        archives = []
        for name in ("first.zip", "second.zip"):
            path = self.tmp / name
            archive(ROOT, files, path)
            verify(path, files)
            archives.append(file_hash(path))
        self.assertEqual(*archives)
        with ZipFile(self.tmp / "first.zip", "a") as bundle:
            bundle.writestr("extra.txt", "omitted")
        with self.assertRaises(Problem):
            verify(self.tmp / "first.zip", files)

    def test_reviewed_web_editions(self):
        files = collect(ROOT)
        for name in ("ece210", "ece313"):
            prefix = f"examples/{name}/"
            self.assertIn(prefix + "index.html", files)
            video = next(k for k in files if k.startswith(prefix) and k.endswith(".mp4"))
            for key in (video, prefix + "source/films.json", prefix + "media/extra.mp4"):
                with self.subTest(key=key), self.assertRaises(Problem):
                    verify_editions({**files, key: "0" * 64})
            for notice in ("LICENSE", "LICENSE-content.txt", "assets/nunito-OFL.txt"):
                with self.subTest(notice=notice), self.assertRaises(Problem):
                    verify_editions({k: v for k, v in files.items() if k != prefix + notice})

        for name in ("ece110", "math416"):
            prefix = f"examples/{name}/"
            for path in ("source/course.json", "site/index.html", "site/courseflow.json",
                         "LICENSE-content.txt", "site/LICENSE.txt", "site/assets/OFL.txt"):
                with self.subTest(course=name, path=path), self.assertRaises(Problem):
                    verify_editions({k: v for k, v in files.items() if k != prefix + path})
            with self.assertRaises(Problem):
                verify_editions({**files, prefix + "site/media/extra.wav": "0" * 64})

    def test_readme_previews_are_reviewed(self):
        files = collect(ROOT)
        previews = {name for name in files if name.startswith("docs/previews/")}
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(previews)
        self.assertEqual(set(re.findall(r'(?:src|srcset)="([^"]+)"', readme)), previews)
        name = min(previews)
        for altered in (
            {**files, name: "0" * 64},
            {k: v for k, v in files.items() if k != name},
            {**files, "docs/previews/extra.webp": files[name]},
        ):
            with self.assertRaisesRegex(Problem, "docs/previews/"):
                verify_editions(altered)

    def test_allowlist_paths_are_literal_and_relative(self):
        for rule in ("!/../x", "!//x", "!/x/./y", "!/x//y", "!/x/*", "!/x/.git/config"):
            with self.subTest(rule=rule), self.assertRaises(Problem):
                listed([rule])

    def test_incremental_review_target_changes_from_cue_to_part(self):
        source = self.tmp / "project"
        site, clean = self.tmp / "site", self.tmp / "clean"
        shutil.copytree(EXAMPLES / "starter", source)
        compile_course(source, site, strict=True)
        page = site / "pages/strips.html"
        earlier = page.read_bytes()
        self.assertIn(b"cue=overlap#slide-turn", earlier)

        # Keep the referring file and its neighboring slides unchanged.
        path = source / "activities/border.json"
        lesson = load(path)
        film, final = lesson["slides"]
        film["id"] = "demonstration"
        question = {
            "id": "turn",
            "title": "The shared corner",
            "kind": "problem",
            "parts": [
                {
                    "id": "overlap",
                    "prompt": "How many tiles belong to both runs?",
                    "fields": [{"id": "count", "type": "number", "label": "Tiles", "key": 1}],
                    "solution": "Only the corner tile belongs to both runs.",
                }
            ],
        }
        lesson["slides"] = [film, question, final]
        write_json(path, lesson)
        incremental = compile_course(source, site, strict=True)
        self.assertEqual(incremental["totals"]["activities_built"], 2)
        self.assertIn(b"#part-overlap", page.read_bytes())
        compile_course(source, clean, strict=True, fresh=True)
        self.assertEqual(inventory(site), inventory(clean))

        # The old slide anchor still exists, but the cue only exists on the renamed film.
        page.write_bytes(earlier)
        manifest = load(site / "courseflow.json")
        manifest["files"]["pages/strips.html"] = file_hash(page)
        write_json(site / "courseflow.json", manifest)
        with self.assertRaisesRegex(Problem, "review cue"):
            check_site(site)

    def test_high_signal_scan(self):
        for sample in [
            "z" + "@" + "example.invalid",
            "-" * 5 + "BEGIN " + "PRIVATE " + "KEY" + "-" * 5,
            "%2F" + "ho" + "me%2Fname%2Ffile",
            "a" * 280,
            "data:" + "audio/mpeg",
            "a" + "\x00" + "b",
        ]:
            with self.assertRaises(Problem):
                scan_text("temp.txt", sample.encode())
