"""Use editable spreadsheet inputs through exactly the same build and review path."""

import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

from courseflow.__main__ import run
from courseflow.build import compile_course
from courseflow.catalog import read_course
from courseflow.checks import inventory
from courseflow.common import Problem, load, write_json


class Workbook(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.project = self.root / "project"
        run(Namespace(action="init", project=self.project, template="workbook"))
        self.tables = self.project / "tables"

    def test_counts_and_changing_selection(self):
        def fields(slide):
            return [f.get("key") for p in slide["parts"] for f in p["fields"]]

        catalog = read_course(self.project)
        a = catalog.activities
        start, prompt, comparison = a["parcels"]["slides"]
        self.assertTrue(start["cues"][-1]["predict"])
        self.assertEqual(fields(prompt), [8 + 12])
        self.assertEqual(
            comparison["scene"]["items"]["row-other-1"]["text"], r"\frac{8}{10}=\frac{4}{5}"
        )
        passed = 100 - (8 + 12)
        self.assertEqual(fields(a["reverse"]["slides"][0]), [passed, (10 - 8) / passed])
        self.assertEqual(fields(a["inspect"]["slides"][0]), [15 / (15 + 10 + 25), None])
        self.assertEqual(15 / 50, 0.5 * (15 / 25))
        self.assertNotEqual(15 / 30, 0.5 * (15 / 25))

    def test_included_csv_is_an_incremental_dependency(self):
        site = self.root / "site"

        def build():
            return compile_course(self.project, site, strict=True)["totals"]

        self.assertEqual(build()["activities_built"], 3)
        self.assertEqual(build()["files_written"], 0)
        script = self.tables / "flags.csv"
        script.write_text(script.read_text().replace("The rest are fine.", "The others are fine."))
        change = build()
        self.assertEqual(change["activities_built"], 1)
        self.assertIn("The others are fine.", (site / "pages/parcels.html").read_text())
        bank = self.tables / "inspect.csv"
        bank.write_text(
            bank.read_text().replace("Count the flagged parcels", "Count all flagged parcels")
        )
        self.assertEqual(build()["files_written"], 1)
        fresh = self.root / "fresh"
        compile_course(self.project, fresh)
        self.assertEqual(inventory(site), inventory(fresh))

    def test_no_file_escape(self):
        a = self.project / "activities/inspect.json"
        for name in ("../exercises.csv", "activities/parcels.json"):
            d = load(a)
            d["slides"] = [{"bank": name}]
            write_json(a, d)
            with self.assertRaises(Problem):
                read_course(self.project)

    def test_invalid_storyboard(self):
        script = self.tables / "flags.csv"
        base = script.read_text()
        for bad in (
            base.replace(",yes,", ",maybe,"),
            base.replace("slide,title", "slide,nickname"),
            base + ",extra",
        ):
            script.write_text(bad)
            with self.assertRaisesRegex(Problem, "flags.csv"):
                read_course(self.project)
