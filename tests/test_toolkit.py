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
from courseflow.common import EXAMPLES, PACKAGE, Problem
from courseflow.output import archive
from tools.release import collect, scan_text, verify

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
            archives.append(path.read_bytes())
        self.assertEqual(*archives)
        with ZipFile(self.tmp / "first.zip", "a") as bundle:
            bundle.writestr("extra.txt", "omitted")
        with self.assertRaises(Problem):
            verify(self.tmp / "first.zip", files)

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
