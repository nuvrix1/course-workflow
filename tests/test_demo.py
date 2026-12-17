"""Independently compute numeric and endpoint keys for the shipping examples."""

import unittest
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory

from courseflow.build import compile_course
from courseflow.catalog import read_course
from courseflow.common import EXAMPLES
from courseflow.evidence import audit_timeline


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = read_course(EXAMPLES / "demo")
        cls.parts = {
            (aid, part["id"]): part
            for aid, activity in cls.catalog.activities.items()
            for s in activity["slides"]
            for part in s.get("parts", [])
        }

    def test_grade_key_derivations(self):
        p = self.parts
        a = 7 - 4
        gap = 20 - 5
        crossing = F(gap, a)
        first = (12 - 4) // 4
        end = 3 + (4 + 3 * 4 - 12) // 2
        test = {
            ("gauges", "fill"): [a, gap, crossing],
            ("gauges", "late"): [F(60 * (20 - (5 + 3 * (crossing - 1))), 7)],
            ("gauges", "inverse"): [6 - F(18 - 9, 4)],
            ("gauges", "gain"): [F(8, 2)],
            ("gauges", "drain"): [9 - 4],
            ("valves-check", "pause"): ["flat", "parallel"],
            ("rounds", "offset"): [next(t for t in range(1, 8, 2) if t >= 3.5)],
            ("rounds-check", "edges"): [
                next(t for t in (0, 3, 6, 9) if t >= x) for x in (2.99, 3, 3.01)
            ],
            ("watch", "turn"): [4 + 3 * 4],
            ("watch", "crossings"): [first, end],
            ("watch", "reports"): [
                next(t for t in range(0, 9, 4) if first <= t <= end),
                16 - (4 - 3) * 2,
            ],
            ("watch", "spacing"): [F(3, 2)],
            ("patrol", "detect"): [3 + 2 * 6 - 3 * (7 - 6), None],
            ("dispatch", "interval"): [F(9, 7), "closed", F(9, 4), "open"],
            ("dispatch", "launch"): [F(15 * 7, 9)],
            ("dispatch", "discrete"): [next(m for m in range(20) if F(9, 7) * m >= 15)],
            ("dispatch", "test"): [F(9 * 2, 4 + 7)],
        }
        for name, expected in test.items():
            fields = p[name]["fields"]
            for actual, correct in zip(fields, expected, strict=True):
                if name == ("rounds-check", "edges"):
                    self.assertEqual(actual["key"], {3: "three", 6: "six"}[correct])
                elif isinstance(correct, str):
                    self.assertEqual(actual["key"], correct)
                elif correct is not None:
                    self.assertAlmostEqual(actual["key"], float(correct))
        all_numbers = {
            name for name, part in p.items() if any(f["type"] == "number" for f in part["fields"])
        }
        self.assertFalse(all_numbers - set(test))

    def test_endpoints(self):
        rates = {
            "smaller": F(8, 5),
            "lower": F(5, 3),
            "middle": F(2),
            "almost": F(249, 100),
            "upper": F(5, 2),
        }
        accepted = [id for id, r in rates.items() if 4 + 4 * r < 14 <= 4 + 6 * r]
        self.assertEqual(self.parts["calibration", "bounds"]["fields"][0]["key"], accepted)
        strict = [
            "include" if 4 + 4 * r <= 14 < 4 + 6 * r else "exclude" for r in [F(5, 3), F(5, 2)]
        ]
        self.assertEqual(
            [f["key"] for f in self.parts["calibration-check", "rule"]["fields"]], strict
        )

    def test_shared_and_optional(self):
        required = list(self.catalog.path())
        self.assertEqual(len(set(required)), len(required))
        self.assertEqual([s for a, s in required if a == "watch"], ["relief", "schedule"])
        self.assertLess(
            required.index(("rounds-check", "gap")), required.index(("watch", "relief"))
        )
        self.assertNotIn(("dispatch", "example"), required)
        self.assertNotIn(("gauges", "steps"), required)
        self.assertNotIn("patrol", [a for a, s in required])

    def test_build_and_aligned_actions(self):
        with TemporaryDirectory() as folder:
            site = Path(folder) / "site"
            result = compile_course(EXAMPLES / "demo", site, strict=True)
            self.assertGreaterEqual(result["totals"]["films"], 20)
            self.assertEqual(result["totals"]["units"], 4)
            audit = audit_timeline(site, "calibration", "deadline")
            run = next(p for p in audit if p["id"] == "run")
            self.assertTrue(any(a["action"] == "frame" for a in run["actions"]))
            self.assertEqual([a["lead_ms"] for a in run["actions"] if a["item"] == "result"], [0])
