import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from courseflow.common import Problem
from courseflow.usage import ledger


class LedgerTests(unittest.TestCase):
    def test_separate_lanes(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "usage.jsonl"

            def transact(lane, task, kind, **data):
                return ledger(
                    path,
                    target=100,
                    ceiling=200,
                    event=dict(lane=lane, task=task, kind=kind, **data),
                )

            transact(
                "development", "lesson", "record", input=200, cached_input=100, output=45, usd=".25"
            )
            held = transact("validation", "pilot", "reserve", tokens=150)
            self.assertEqual(held["development"]["total"], 245)
            self.assertEqual(held["ceiling_remaining"], 50)
            with self.assertRaises(Problem):
                transact("validation", "more", "reserve", tokens=51)
            full = transact("validation", "pilot", "record", input=80, cached_input=40, output=15)
            self.assertEqual(full["target_remaining"], 5)
            self.assertEqual(full["validation"]["reserved"], 0)
            self.assertEqual(full["validation"]["unpriced"], 1)
            with self.assertRaises(Problem):
                transact("validation", "pilot", "record", input=1, cached_input=0, output=0)
            self.assertEqual(len(path.read_text().splitlines()), 3)
            transact("validation", "extra", "reserve", tokens=90)
            self.assertEqual(transact("validation", "extra", "cancel")["ceiling_remaining"], 105)

    def test_ledger_keeps_limits_without_personal_defaults(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "usage.jsonl"
            event = {"lane": "validation", "task": "first", "kind": "reserve", "tokens": 22}
            self.assertIsNone(ledger(path)["ceiling"])
            with self.assertRaises(Problem):
                ledger(path, event=event)
            ledger(path, ceiling=30, target=20, event=event)
            self.assertEqual(ledger(path)["ceiling_remaining"], 8)
            self.assertEqual(ledger(path)["target_remaining"], -2)
            with self.assertRaises(Problem):
                ledger(path, ceiling=300)
            with self.assertRaises(Problem):
                ledger(path, event={**event, "task": "second"})
            with self.assertRaises(Problem):
                ledger(
                    path,
                    event={
                        **event,
                        "kind": "record",
                        "usd": "nan",
                        "input": 1,
                        "cached_input": 0,
                        "output": 0,
                    },
                )
            self.assertEqual(ledger(path)["validation"]["reserved"], 22)
