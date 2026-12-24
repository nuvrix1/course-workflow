"""Independent calculations for the complete engineering courses' final challenges."""

import json
import unittest
from math import ceil, comb, cos, erf, exp, factorial, log, pi, sqrt
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_source(course, filename):
    return json.loads((EXAMPLES / course / "source" / filename).read_text(encoding="utf-8"))


class Challenges(unittest.TestCase):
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
