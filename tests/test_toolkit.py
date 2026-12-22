"""Local checks for the stand-alone inspection scripts and source packaging."""

import importlib.util
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow.build import compile_course
from courseflow.common import EXAMPLES, PACKAGE, Problem, file_hash
from courseflow.output import archive
from tools.release import collect, listed, scan_text, verify, verify_editions

ROOT = PACKAGE.parent
SKILL = ROOT / "convert-course"


class PublicToolkit(unittest.TestCase):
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

    def test_allowlist_paths_are_literal_and_relative(self):
        for rule in ("!/../x", "!//x", "!/x/./y", "!/x//y", "!/x/*", "!/x/.git/config"):
            with self.subTest(rule=rule), self.assertRaises(Problem):
                listed([rule])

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
