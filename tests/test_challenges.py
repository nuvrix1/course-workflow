"""Independent calculations for each course's unit challenges."""

import json
import unittest
from math import ceil, comb, cos, erf, exp, factorial, log, pi, sqrt
from pathlib import Path

from courseflow.catalog import read_course

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_source(course, filename):
    return json.loads((EXAMPLES / course / "source" / filename).read_text(encoding="utf-8"))


class Challenges(unittest.TestCase):
    def check_homework(self, course, expected, *, proofs=False):
        project = read_course(EXAMPLES / course / "source")
        rubrics = set()
        for unit, answers in zip(project.units, expected, strict=True):
            with self.subTest(course=course, unit=unit["id"]):
                activity = project.activities[unit["homework"]]
                (part,) = [p for s in activity["slides"] for p in s.get("parts", [])]
                fields = part["fields"]
                if proofs:
                    *fields, proof = fields
                    self.assertEqual((proof["id"], proof["type"]), ("proof", "written"))
                    self.assertNotIn("key", proof)
                    rubric = proof["rubric"].strip()
                    self.assertTrue(rubric and part["solution"].strip())
                    self.assertNotIn(rubric, rubrics)
                    rubrics.add(rubric)
                self.assertEqual([f["id"] for f in fields], list(answers))
                for field in fields:
                    value = answers[field["id"]]
                    if isinstance(value, str):
                        self.assertEqual(field["type"], "choice")
                        self.assertEqual(field["choices"][field["key"]], value)
                    else:
                        number, label = value if isinstance(value, tuple) else (value, "")
                        self.assertEqual(field["type"], "number")
                        self.assertEqual(field.get("unit", ""), label)
                        self.assertAlmostEqual(field["key"], number, delta=1e-12)
                        if "three decimals" in part["prompt"] and field["id"] == "rms":
                            self.assertLessEqual(abs(round(number, 3) - number), field["abs"])

    def test_introduction_to_electronics(self):
        # Use volts, kilohms and milliamps unless the field calls for a conversion.
        branch = (54 - 10 * 12 / 4) / 4
        # Charge added times mean capacitor voltage.
        added = 0.4 * (10 - 5) * (10 + 5) / 2
        heater = 16 / (1 + 2 * (1 / 3 + 1 / 6))
        meter = (12 - 6) / 2 - 6 / 4
        cycle = (6**2 * 2 + (-3)**2 * 3) / 3  # mW ms = µJ
        resistance = (7 - 4) / (5 - 2)
        emf = 4 + 5 * resistance
        series = 3 * (15 / 9 - 1)
        b = (3 - 9 / 2) / (1 / 2 + 1 / 4)
        clip = 1.8 + 0.6
        base, limit = (3.1 - 0.7) / 60, (3.8 - 0.2) / 1.5
        swing = min(12 - 7, 7 - 0.2)
        self.assertTrue(7 - swing <= 12 / 2 <= 7 + swing)
        peak = 12**2 / (4 * 3)  # Vertex of v(12 − v)/3.
        (drain,) = [v for v in (1, 2, 3) if 9 - (3 - v)**2 == 6 - v]
        rise = 12 * 1.5**2  # Supply energy in pJ, including charging loss.
        frequency = 2000 / 5000  # Rises per microsecond.
        points = [("A", 0.2, 19), ("B", 0.4, 16), ("C", 0.5, 11)]
        point, volts, ma = max(points, key=lambda p: p[1] * p[2])
        self.check_homework("ece110", [
            {"current": (branch, "mA"), "resistance": (12 / branch, "kΩ")},
            {"increase": (added, "J"), "time": (added / (8 * 0.75), "s")},
            {"voltage": (heater, "V"), "element": (heater**2 / 3, "mW"),
             "ballast": ((16 - heater)**2 / 2, "mW")},
            {"current": (meter, "mA"), "meter": (6 / meter, "kΩ"), "tap": (12 * 4 / 6, "V")},
            {"rms": (sqrt(cycle * 3 / 5), "V"), "power": (cycle / 5, "mW"),
             "energy": (cycle, "µJ")},
            {"open": (emf, "V"), "series": (resistance, "kΩ"),
             "port": (3 * (emf + 3 * resistance), "mW")},
            {"series": (series, "kΩ"), "short": (15 / series, "mA"),
             "load": (4 * (15 / (series + 4))**2, "mW")},
            {"a": (b + 9, "V"), "b": (b, "V"), "current": (b / 4, "mA")},
            {"low": (min(1, clip), "V"), "high": (min(5.4, clip), "V"),
             "current": ((5.4 - clip) / 1.5, "mA")},
            {"drive": (base * 1000, "µA"), "load": (min(75 * base, limit), "mA"),
             "gain": (limit / base, "A/A")},
            {"input": (swing / 3, "V"), "peak": (peak, "mW"),
             "decision": "Exceeded" if peak > 10 else "Sufficient"},
            {"decision": f"{drain} V", "current": (6 - drain, "mA"),
             "dissipation": (drain * (6 - drain), "mW")},
            {"energy": (rise, "pJ"), "average": (rise * frequency, "µW"),
             "new": (24 * 1**2 * frequency, "µW")},
            {"decision": point, "load": (1000 * volts / ma, "Ω"),
             "efficiency": (100 * volts * ma / 40, "%")},
        ])

    def test_abstract_linear_algebra(self):
        # Verify S^5 directly, independently of the eigenbasis solution.
        x, y = 2, 0
        for _ in range(5):
            x, y = x + 2 * y, 2 * x + y
        # A scaled swap squares to ab times the identity.
        a, b = -4, 4
        # Enumerate the two-block partitions allowed by dim ker(N) = 2.
        blocks = [(3, 1), (2, 2)]
        (sizes,) = [pair for pair in blocks
                    if [sum(min(k, n) for n in pair) for k in (1, 2, 3)] == [2, 3, 4]]
        self.check_homework("math416", [
            {"constant": 3 * (-1) - 4},
            {"copies": next(n for n in range(1, 6) if n % 5 == 0)},
            {"dimension": 4 - 1},  # One nonzero linear constraint, p(2) − p(−2).
            {"nullity": 3 - 2},  # The images of 1 and t span the target.
            {"low": -1, "high": 1},  # det(T) = a² − 1.
            {"x": 2 * (5 - 2) - 2, "y": -2},
            {"x": x, "y": y},
            {"distance": (5 - 1)**2 / (1**2 + (-1)**2)},
            {"largest": max(abs(a), abs(b)), "eigen": "None" if a * b < 0 else "Exists"},
            {"size": max(sizes), "trace": -3 * sum(sizes), "det": (-3)**sum(sizes)},
        ], proofs=True)

    def test_circuits_and_signals(self):
        units = read_source("ece210", "units.json")

        def pulse(t):
            return t * (5 - t) if 0 < t < 5 else 0

        def energy(w):
            # Integrate the squared spectral magnitude from zero to w.
            return w - w**2 / 6 + w**3 / 108

        impedance = 6 + 1000j * 0.010 + 1 / (1000j * 500e-6)
        expected = [
            (5 * (-0.4 * 3 + 0.15 * 2), "J"),
            (12 * (1 / (1 + 2) - 5 / (3 + 5)), "V"),
            ((3 - 0.60) / (0.60 / 3), "kΩ"),
            (8 * (2 * exp(-0.025 * 8 / 0.40)) ** 2, "W"),
            (5 - (10 / (1 + 0.25 * 8j)).real, "V"),
            (6 * abs(20 / impedance) ** 2 / 2, "W"),
            (1000 * 9 / (500 - 200), "mH"),
            (2 * abs((-3 + 4j) * (-1j / 4)), "V"),
            (100 * energy(3) / energy(6), "%"),
            (4 * cos(pi / 3), "V"),
            (-(min(4, 5.5 - 1) ** 2 - max(0, 5.5 - 3) ** 2), ""),
            (3 * pulse(4.5 - 1) - pulse(4.5 - 4), ""),
            (14 / (-5 - 2), ""),  # The pole at 2 contributes only before t = 0.
            (48 * 0.25 * exp(-4 * 0.25), "V"),
        ]
        for number, (unit, result) in enumerate(zip(units, expected, strict=True), 1):
            with self.subTest(unit=number):
                value, label = result
                question = unit["challenge"]
                self.assertEqual(unit["number"], number)
                self.assertEqual(question["unit"], label)
                self.assertAlmostEqual(question["answer"], value, delta=1e-12)
                if "two decimal places" in question["prompt"]:
                    self.assertLessEqual(abs(round(value, 2) - value), question["tolerance"])

    def test_engineering_probability(self):
        challenges = read_source("ece313", "challenges.json")
        groups = comb(10, 4)
        # Expectations over the four possible refinement counts.
        weights = [(k + 1) / 10 for k in range(4)]
        mean = sum(p * k for k, p in enumerate(weights))
        energy = sum(p * (2 + k**2) for k, p in enumerate(weights))
        variance = sum(p * (2 + k**2 - energy) ** 2 for k, p in enumerate(weights))

        # The path state is shared by every packet in a frame.
        paths = [(0.25, 0.7), (0.75, 0.1)]
        loss = sum(p * q for p, q in paths)
        cutoff = ceil(3 / log(2))
        false_alarm = 1 - sum(exp(-3) * 3**k / factorial(k) for k in range(cutoff))
        clipped = 0.8 * 0.2 + 0.2 * 0.5

        def survival(hours):
            rate = 2 * hours
            return exp(-rate) * (1 + rate + rate**2 / 2)

        # Joint probabilities of each flag pair with failure and survival.
        flags = [(0.01, 0.72), (0.015, 0.09), (0.025, 0.072), (0.05, 0.018)]
        readings = [(0, 0.5), (1, 0.25), (4, 0.25)]

        def moment(fn):
            return sum(p * fn(x, min(x, 2)) for x, p in readings)

        mx, my = moment(lambda x, y: x), moment(lambda x, y: y)
        slope = moment(lambda x, y: (x - mx) * (y - my)) / moment(lambda x, y: (y - my)**2)
        coefficient = 3 / 4
        residual = 9 - coefficient * 3
        expected = [
            [groups, 1 - comb(6, 4) / groups, comb(4, 2) * comb(6, 2) / groups / 2],
            [1 / sum(range(1, 5)), mean, energy, variance],
            [
                loss, 0.25 * 0.7 / loss, sum(p * q**2 for p, q in paths) / loss,
                sum(p * comb(4, 2) * q**2 * (1 - q)**2 for p, q in paths),
            ],
            [4 / 3, 2**4 * exp(-3), cutoff, false_alarm],
            [clipped, 0.1 / clipped, 1 / (2 + 1), 0.8 * 0.2 + 2 * 0.2 * 0.5],
            [3 / 2, survival(1), survival(2) / survival(1)],
            [1 / 3, 2 / (6 * 0.5), 1 / (6 * 1.5), (sqrt(3) - sqrt(2)) / 3],
            [
                sum(a + b for a, b in flags[2:]), 0.05 / sum(flags[-1]),
                sum(a > b for a, b in flags), sum(min(a, b) for a, b in flags),
            ],
            [1 / 0.5, 0.6 / 2, 1 - 0.8**2, 1 / 12 - 1 / 9],
            [moment(lambda x, y: y - x), moment(lambda x, y: (y - x)**2), slope, 0],
            [coefficient, residual, residual + (2 * coefficient)**2, erf(1 / sqrt(2 * residual / 27))],
        ]
        self.assertEqual(len(challenges), len(expected))
        for n, values in enumerate(expected, 1):
            questions = challenges[f"u{n:02}"]["parts"]
            for j, (question, value) in enumerate(zip(questions, values, strict=True), 1):
                with self.subTest(unit=n, part=j):
                    self.assertAlmostEqual(question["answer"], value, delta=1e-12)
