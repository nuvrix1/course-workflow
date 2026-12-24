"""Component checks on entirely synthetic records. No browser or network dependency."""

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow.boards import data_point
from courseflow.build import compile_course
from courseflow.catalog import check_axis, check_expression, check_field, read_course
from courseflow.checks import MANIFEST, check_site, inventory
from courseflow.common import EXAMPLES, Problem, digest, load, write_json
from courseflow.mathtext import math, rich
from courseflow.output import archive
from courseflow.server import byte_range
from courseflow.timeline import captions_for, locate, produce, stamp
from courseflow.voice import Narrator, Take, estimate, pronounce, valid_take, wav


class Components(unittest.TestCase):
    def test_word_occurrences(self):
        text = "Three, then three more. Now three."
        self.assertEqual(locate(text, ["three", 3]), 5)
        self.assertEqual(locate(text, "THREE more"), 2)
        self.assertEqual(locate(text, 0), 0)
        for anchor in ("three", "What", ["three", 4], 6, -1, False):
            with self.assertRaises(Problem):
                locate(text, anchor)

    def test_captions_protect_answer(self):
        parts = captions_for(
            "The higher reading is nine liters.", [200, 600, 950, 1350, 1800, 2200], 4300, {4}
        )
        self.assertEqual(next(t for t, e, c in parts if "nine" in c), 1800)
        self.assertEqual(stamp(3703001), "01:01:43.001")

    def test_time_and_pauses(self):
        cue = {
            "id": "new",
            "label": "Measure",
            "say": "Does the water reach the line now?",
            "predict": True,
            "events": [{"at": "now", "show": ["line"]}],
        }
        f = produce({"scene": {}, "cues": [cue]}, Narrator(None), {})
        clock = f.timeline
        self.assertGreaterEqual(clock["duration"] - clock["events"][0]["t"], 5400)
        self.assertEqual(clock["events"][0]["t"], clock["cues"][0]["words"][-1])
        self.assertLess(
            estimate("Count the tiles.", 1).duration, estimate("Count the tiles.", 0.8).duration
        )

    def test_reject_impossible_motion(self):
        cue = {
            "id": "hide",
            "label": "Remove a line",
            "say": "Now erase the line.",
            "events": [{"at": "erase", "hide": ["line"]}],
        }
        with self.assertRaisesRegex(Problem, "visible"):
            produce({"scene": {}, "cues": [cue]}, Narrator(None), {})

    def test_math(self):
        self.assertIn("<msubsup>", math(r"V_0^2"))
        self.assertIn("<mfrac>", rich(r"Area \(\frac{a}{b}\)"))
        self.assertNotIn("<img", rich("<img src=x>"))
        self.assertNotIn("<script>", math(r"\text{<script>}"))
        for invalid in ("{", "a__2", r"\input{abc}", "^2"):
            with self.assertRaises(Problem):
                math(invalid)

    def test_lab(self):
        check_expression("cos(x) + 2^a", {"x", "a"})
        check_expression("abs(i1-j2)*x + sin(pi/2)", {"i1", "j2", "x"})
        for invalid in [
            "x//2", "f(x)", "1+(x", "x[0]", "q+3", "sin*x", "(sin)(x)", "0xff*x", "0o7", "0b10"
        ]:
            with self.assertRaises(Problem):
                check_expression(invalid, {"x"})
        with self.assertRaises(Problem):
            check_axis(["", 0, 1, 0.1])
        self.assertEqual(
            data_point({"x": ["x", 0, 10, 1], "y": ["y", 0, 100, 10]}, (5, 50)), (490, 315)
        )

    def test_keys_and_judgement(self):
        check_field(
            {"id": "word", "type": "written", "label": "Why?", "rubric": "Include both quantities."}
        )
        with self.assertRaises(Problem):
            check_field({"id": "word", "type": "written", "label": "Why?", "key": "equal"})
        with self.assertRaises(Problem):
            check_field(
                {
                    "id": "a",
                    "type": "choice",
                    "label": "Select",
                    "choices": {"a": "A", "b": "B"},
                    "key": "c",
                }
            )

    def test_local_voice(self):
        pronunciation, offsets = pronounce(
            "Flix, one.", {"one": ["W", "AH1", "N"]}, {"flix": "/flɪks"}
        )
        self.assertEqual(pronunciation, "flɪks, wˈʌn.")
        self.assertEqual(offsets, [1, 8])
        with self.assertRaisesRegex(Problem, "spoken words"):
            pronounce("Blorpt.", {}, {})
        self.assertFalse(valid_take(Take([0, 7, 1], 10, bytes(480)), 3))
        self.assertEqual(len(wav(bytes(480))), 524)

    def test_byte_ranges(self):
        for header, expected in (
            ("bytes=5-9", (5, 9)),
            ("bytes=6-", (6, 9)),
            ("bytes=-5", (5, 9)),
            ("bytes=1-12", (1, 9)),
        ):
            self.assertEqual(byte_range(header, 10), expected)
        for header in ("bytes=-0", "bytes=10-", "bytes=-", "bytes=1-2,3-4"):
            with self.assertRaises(ValueError):
                byte_range(header, 10)


class Pilot(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "src"
        self.out = self.root / "course"
        shutil.copytree(EXAMPLES / "starter", self.project)

    def change(self, activity, mutate):
        path = self.project / "activities" / (activity + ".json")
        d = load(path)
        mutate(d["slides"][0])
        write_json(path, d)

    def test_structural_guards(self):
        self.change("border", lambda s: s.update(title="How many tiles?"))
        with self.assertRaisesRegex(Problem, "topic"):
            read_course(self.project)
        self.change("border", lambda s: s.update(title="Shared edges", unknown=True))
        with self.assertRaisesRegex(Problem, "Unknown"):
            read_course(self.project)

    def test_parser_rejects_duplicates(self):
        (self.project / "course.json").write_text('{"x":1,"x":2}')
        with self.assertRaisesRegex(Problem, "Duplicate"):
            read_course(self.project)

    def test_increment_and_revision(self):
        initial = compile_course(self.project, self.out, strict=True)
        self.assertEqual(initial["totals"]["activities_built"], 3)
        self.assertEqual(check_site(self.out)["fields"], 4)
        first = inventory(self.out)
        same = compile_course(self.project, self.out)
        self.assertEqual(same["totals"]["files_written"], 0)
        self.assertEqual(same["totals"]["activities_reused"], 3)
        self.change("strips", lambda s: s["parts"][0].update(hint="Look for overlap."))
        after = compile_course(self.project, self.out)
        self.assertEqual(after["totals"]["activities_built"], 1)
        self.assertEqual(after["totals"]["files_written"], 1)
        self.assertNotEqual(first, inventory(self.out))
        clean = self.root / "fresh"
        compile_course(self.project, clean)
        self.assertEqual(inventory(clean), inventory(self.out))

    def test_no_accidental_source_publication(self):
        secret = b"FOR-PRIVATE-REVIEW-ONLY"
        (self.project / "scratch.txt").write_bytes(secret)
        compile_course(self.project, self.out)
        hashes = inventory(self.out)["files"]
        self.assertTrue(all(secret not in (self.out / k).read_bytes() for k in hashes))
        (self.out / "unsaved.txt").write_bytes(secret)
        with self.assertRaisesRegex(Problem, "Unmanaged"):
            compile_course(self.project, self.out)
        self.assertEqual((self.out / "unsaved.txt").read_bytes(), secret)

    def test_no_script_injection(self):
        self.change("order", lambda s: s.update(body=["</article><script>alert(42)</script>"]))
        compile_course(self.project, self.out)
        self.assertNotIn("<script>alert", (self.out / "pages/order.html").read_text())

    def test_failed_build_preserves_previous(self):
        compile_course(self.project, self.out)
        before = inventory(self.out)
        self.change("border", lambda s: s["cues"][1]["events"][0].update(at="missing"))
        with self.assertRaises(Problem):
            compile_course(self.project, self.out)
        self.assertEqual(before, inventory(self.out))

    def test_managed_output_only(self):
        with self.assertRaises(Problem):
            compile_course(self.project, self.project / "out")
        self.out.mkdir()
        (self.out / "index.html").write_text("other")
        with self.assertRaises(Problem):
            compile_course(self.project, self.out)
        self.assertEqual((self.out / "index.html").read_text(), "other")

    def test_portable_zip(self):
        compile_course(self.project, self.out)
        files = [MANIFEST, *inventory(self.out)["files"]]
        targets = [self.root / "a.zip", self.root / "b.zip"]
        for target in targets:
            archive(self.out, files, target)
            with ZipFile(target) as z:
                self.assertTrue(all(x.date_time[0] == 1980 and not x.extra for x in z.infolist()))
        self.assertEqual(*[digest(p.read_bytes()) for p in targets])


if __name__ == "__main__":
    unittest.main()
