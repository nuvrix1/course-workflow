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
