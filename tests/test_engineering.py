"""Check the teaching decisions and build commands in the engineering walkthrough."""

import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from courseflow.build import compile_course
from courseflow.catalog import read_course
from courseflow.checks import check_site
from courseflow.common import PACKAGE
from courseflow.evidence import audit_timeline, route

PILOTS = PACKAGE.parent / "examples" / "pilots"


def answers(name):
    course = read_course(PILOTS / name)
    return {
        part["id"]: [field["key"] for field in part["fields"]]
        for activity in course.activities.values()
        for slide in activity["slides"]
        for part in slide.get("parts", [])
    }


class Engineering(unittest.TestCase):
    def test_meter_loading(self):
        keys = answers("ece210")
        self.assertEqual(keys["change"], ["meter"])
        self.assertEqual(keys["direct"], ["one"])
        self.assertEqual(keys["buffer"], [4, 0])
        # Use the loop current in mA and the actual current available to the load.
        direct = 3 / (4 + 8) * 8
        buffered = min(3 / 8, 0.2) * 8
        self.assertLess(abs(3 - direct), abs(3 - buffered))
        self.assertEqual(keys["readings"], [direct, buffered, "direct"])
        self.assertEqual(direct, min(3 / 8, 0.25) * 8)  # Walkthrough edit

    def test_pattern_probabilities(self):
        keys = answers("ece313")
        self.assertEqual(keys["both"], ["both"])
        self.assertEqual(keys["on"], ["patterns"])
        flags = list(product((0, 1), repeat=3))
        hits = sum(sum(pattern) == 2 for pattern in flags)
        self.assertEqual(keys["uniform"], [hits / len(flags)])
        self.assertAlmostEqual(keys["weighted"][0], 0.5 * hits / (len(flags) - 1))

    def test_silent_pilots(self):
        cases = [
            ("ece210", "loading", "meter", "sensor", "Circuits and Signals contributors"),
            ("ece313", "readings", "patterns", "lamps", "Engineering Probability contributors"),
        ]
        for name, unit, activity, slide, credit in cases:
            with self.subTest(course=name), TemporaryDirectory() as folder:
                project, site = PILOTS / name, Path(folder) / "site"
                stages = route(project, unit, details=True)["required"]
                self.assertEqual(
                    [s["activity"] for s in stages], ["prelecture", "checkpoint", "homework"]
                )
                compile_course(project, site, strict=True)
                result = check_site(site)
                self.assertEqual((result["films"], result["voiced"]), (1, 0))
                timeline = audit_timeline(site, activity, slide)
                self.assertGreaterEqual(timeline[0]["quiet_ms"], 5000)
                credits = (site / "CREDITS.txt").read_text(encoding="utf-8")
                self.assertIn(credit, credits)
                self.assertIn("https://creativecommons.org/licenses/by/4.0/", credits)
                self.assertIn(f"examples/{name}", credits)
                repeat = compile_course(project, site, strict=True)
                self.assertEqual(repeat["totals"]["files_written"], 0)
