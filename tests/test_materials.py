"""Authoring tests use only temporary, invented teaching material."""

import json
import re
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow import materials
from courseflow.__main__ import run
from courseflow.build import compile_course
from courseflow.catalog import read_course
from courseflow.common import PACKAGE, Problem, digest, load, write_json
from courseflow.templates import board_lesson, import_table
from courseflow.timeline import produce
from courseflow.voice import Narrator


class Materials(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.raw = self.base / "materials"
        self.raw.mkdir()
        self.cache = self.base / "review"
        self.project = self.base / "project"
        run(Namespace(action="init", project=self.project, template="starter"))

    def test_import_and_packet(self):
        sample = "<p>Inspect each tray of pears.</p><textarea>discard</textarea>"
        sample += (
            "<script>discard()</script><div hidden>discard</div><p>Remove any bruised pieces.</p>"
        )
        for name in ("book", "edition"):
            (self.raw / (name + ".html")).write_text(sample)
        (self.raw / ".config").write_text("discard")
        result = materials.index(self.raw, self.cache)
        self.assertEqual((result["passages"], result["unique"]), (2, 1))
        self.assertEqual(materials.index(self.raw, self.cache)["files_reused"], 2)
        packet = self.cache / "tray.json"
        out = materials.packet(self.cache, packet, "Why check the pears?", limit=1024)
        self.assertEqual(out["passages"], 1)
        self.assertEqual(out["utf8_bytes"], packet.stat().st_size)
        self.assertEqual(len(load(packet)["passages"][0]["ids"]), 2)
        self.assertNotIn("discard", packet.read_text())
        self.assertFalse(materials.packet(self.cache, packet, "Why check the pears?")["changed"])
        with self.assertRaises(Problem):
            materials.packet(self.cache, self.cache / "too-small.json", "pears", limit=256)

    def test_search_terms_integrity_and_incremental_edits(self):
        a = self.raw / "a.md"
        b = self.raw / "b.md"
        a.write_text("Rate x compared with a rare signal.")
        b.write_text("Rate rate rate rate. Compare y.")
        materials.index(self.raw, self.cache)
        dest = self.cache / "terms.json"
        materials.packet(self.cache, dest, "x rate", count=1)
        self.assertIn("rare", load(dest)["passages"][0]["text"])
        a.write_text("New evidence changes the calculation.")
        update = materials.index(self.raw, self.cache)
        self.assertEqual((update["passages_removed"], update["passages_indexed"]), (1, 1))
        with self.assertRaises(Problem):
            materials.packet(self.cache, self.cache / "old.json", "rare")
        explicit = next(
            k for k, v in load(self.cache / "index.json")["entries"].items() if v["file"] == "a.md"
        )
        path = self.cache / "chunks" / "lookup.sqlite"
        path.write_bytes(b"truncated")
        with self.assertRaises(Problem):
            materials.packet(self.cache, self.cache / "new.json", "new")
        materials.packet(self.cache, self.cache / "exact.json", "review", ids=[explicit])
        self.assertIn("New", load(self.cache / "exact.json")["passages"][0]["text"])

    def test_duplicate_budget(self):
        for i in range(24):
            (self.raw / f"duplicate-{i}.txt").write_text("Count the gaps.")
        materials.index(self.raw, self.cache)
        dest = self.cache / "focus.json"
        materials.packet(self.cache, dest, "gaps", limit=550)
        passage = load(dest)["passages"][0]
        self.assertEqual(len(passage["ids"]) + passage["additional_sources"], 24)

    def test_hidden_feedback_and_revisions(self):
        (self.raw / "student.html").write_text(
            '<p>One visible problem.</p><div style="display: none !important">WITHHELD</div>'
            "<div data-submission>WITHHELD</div><div data-feedback><b>WITHHELD</b></div>"
            "<div data-private>WITHHELD</div><div data-solution>WITHHELD</div>"
            "<p contenteditable>WITHHELD</p><p>Second visible problem.</p>"
        )
        with ZipFile(self.raw / "story.docx", "w") as doc:
            doc.writestr(
                "word/document.xml",
                '<doc xmlns="urn:word"><p><r><t>Shared question.</t></r>'
                "<del><r><t>WITHHELD</t></r></del><r><rPr><vanish/></rPr>"
                "<t>WITHHELD</t></r></p></doc>",
            )
        with ZipFile(self.raw / "scene.pptx", "w") as doc:
            doc.writestr(
                "ppt/slides/slide7.xml", '<s xmlns="urn:slide" show="0"><p><t>WITHHELD</t></p></s>'
            )
            doc.writestr(
                "ppt/slides/slide8.xml", '<s xmlns="urn:slide"><p><t>Counting links.</t></p></s>'
            )
        result = materials.index(self.raw, self.cache)
        self.assertEqual(result["issues"], 1)
        index = load(self.cache / "index.json")
        self.assertEqual(index["files"]["scene.pptx"]["parts"][0]["locator"], "slide 8/1")
        text = " ".join(p.read_text() for p in (self.cache / "chunks").glob("*.txt"))
        self.assertNotIn("WITHHELD", text)
        for phrase in ["One visible", "Second visible", "Shared question", "Counting links"]:
            self.assertIn(phrase, text)

    def test_office_and_unreadable(self):
        with ZipFile(self.raw / "tray.pptx", "w") as z:
            z.writestr(
                "ppt/slides/slide4.xml", '<s xmlns="urn:slide"><p><t>Count pieces.</t></p></s>'
            )
            z.writestr("ppt/notesSlides/notesSlide4.xml", "Private")
        (self.raw / "photo.png").write_bytes(b"unavailable")
        result = materials.index(self.raw, self.cache)
        self.assertEqual((result["issues"], result["passages"]), (1, 1))
        self.assertEqual(next((self.cache / "chunks").glob("*.txt")).read_text(), "Count pieces.")

    def approve_starter(self):
        (self.raw / "work.md").write_text("Count a turn.")
        materials.index(self.raw, self.cache)
        materials.source_map(self.project, self.cache, start=True)
        path = self.cache / "coverage.json"
        review = load(self.cache / "coverage-start.json")
        review["materials"]["work.md"].update(
            use="adapt", rights="owned", destinations=["border/turn"]
        )
        review["original"] = [d for d in review["reviewed_slides"] if d != "border/turn"]
        for check in review["checks"].values():
            check["evidence"] = "Independent tile count."
        write_json(path, review)
        self.assertFalse(materials.source_map(self.project, self.cache)["issues"])
        return review

    def test_coverage_invalidates(self):
        review = self.approve_starter()
        old = self.project / "activities" / "order.json"
        data = load(old)
        # Unaffected records keep their prior signatures.
        slide = data["slides"][0]
        self.assertEqual(review["reviewed_slides"]["order/mirror"], digest(slide))
        bare = load(self.project / "activities" / "strips.json")["slides"][0]
        self.assertEqual(
            review["checks"]["strips/apart/spare"]["sha256"], digest(bare["parts"][0])
        )
        data["slides"][0]["parts"][0]["fields"][0]["key"] = 33
        write_json(old, data)
        self.assertEqual(len(materials.source_map(self.project, self.cache)["issues"]), 2)
        (self.raw / "work.md").write_text("Change the run.")
        materials.index(self.raw, self.cache)
        self.assertGreater(len(materials.source_map(self.project, self.cache)["issues"]), 2)

    def test_key_depends_on_shared_givens_after_slide_review(self):
        review = self.approve_starter()
        path = self.project / "activities" / "order.json"
        activity = load(path)
        stem = activity["slides"][0]["body"]
        stem[0] = stem[0].replace("eight tiles", "nine tiles")
        write_json(path, activity)
        slides, _ = materials.review_signatures(read_course(self.project))
        review["reviewed_slides"]["order/mirror"] = slides["order/mirror"]
        write_json(self.cache / "coverage.json", review)
        self.assertEqual(
            materials.source_map(self.project, self.cache)["issues"],
            ["Check key and givens for order/mirror/purchase"],
        )

    def test_layer_order_changes_slide_key_and_saved_work(self):
        path = self.project / "activities" / "order.json"
        activity = load(path)
        activity["slides"][0]["scene"] = {
            "alt": "The top edge spans eight tiles.",
            "items": {
                "tile": {"type": "box", "at": [200, 80], "size": [200, 80], "fill": "sky"},
                "label": {"type": "text", "at": [300, 120], "text": "8 tiles"},
            },
        }
        path.write_text(json.dumps(activity), encoding="utf-8")
        self.approve_starter()

        def revisions():
            site = self.base / "site"
            compile_course(self.project, site, strict=True)
            page = (site / "pages" / "order.html").read_text(encoding="utf-8")
            return re.findall('data-version="([^"]+)"', page)

        before = revisions()
        self.assertEqual(len(before), 2)
        # Sorting moves the label behind its opaque tile. Also exercise a timed board.
        path.write_text(json.dumps(activity, sort_keys=True), encoding="utf-8")
        film = self.project / "activities" / "border.json"
        film.write_text(json.dumps(load(film), sort_keys=True), encoding="utf-8")
        self.assertEqual(
            set(materials.source_map(self.project, self.cache)["issues"]),
            {
                "Review edited slide border/turn",
                "Review edited slide order/mirror",
                "Check key and givens for order/mirror/purchase",
            },
        )
        after = revisions()
        self.assertEqual(len(after), 2)
        self.assertTrue(all(a != b for a, b in zip(before, after)))

    def test_coverage_tracks_shared_and_part_figures(self):
        catalog = self.project / "course.json"
        course = load(catalog)
        figures = course["figures"] = {}
        for name in ("frame", "inset", "prompt", "answer", "sketch", "unused"):
            # Coverage checks source bytes without decoding or rendering an image.
            (self.project / f"{name}.png").write_bytes(b"original")
            figures[name] = {
                "file": f"{name}.png",
                "alt": f"Tiles in the {name}",
                "rights": "owned",
                "credit": "Mosaic workshop",
            }
        write_json(catalog, course)
        path = self.project / "activities" / "order.json"
        activity = load(path)
        slide = activity["slides"][0]
        slide["figure"] = "frame"
        slide["scene"] = {
            "alt": "A detail of one corner",
            "items": {
                "corner": {"type": "image", "at": [0, 0], "size": [120, 120], "figure": "inset"}
            },
        }
        slide["parts"][0].update(figure="prompt", solutionFigure="answer")
        slide["parts"][1]["figure"] = "sketch"
        slide["parts"].append(
            {
                "id": "width",
                "prompt": "How many tiles span the top edge?",
                "fields": [{"id": "tiles", "label": "Tiles", "type": "number", "key": 8}],
                "solution": "The width of the frame is eight tiles.",
            }
        )
        write_json(path, activity)
        self.approve_starter()

        def issues():
            return set(materials.source_map(self.project, self.cache)["issues"])

        slide_only = {"Review edited slide order/mirror"}
        purchase = slide_only | {"Check key and givens for order/mirror/purchase"}
        both = purchase | {"Check key and givens for order/mirror/width"}
        for name, expected in (
            ("frame", both),
            ("inset", both),
            ("prompt", purchase),
            ("answer", purchase),
            ("sketch", slide_only),
            ("unused", set()),
        ):
            with self.subTest(figure=name):
                image = self.project / figures[name]["file"]
                image.write_bytes(b"modified")
                self.assertEqual(issues(), expected)
                image.write_bytes(b"original")

        for prop, value in (
            ("alt", "A second arrangement"),
            ("credit", "Tile designers"),
            ("rights", "licensed"),
            ("file", "unused.png"),
        ):
            with self.subTest(property=prop):
                original = figures["answer"][prop]
                figures["answer"][prop] = value
                write_json(catalog, course)
                self.assertEqual(issues(), purchase)
                figures["answer"][prop] = original
        write_json(catalog, course)
        self.assertFalse(issues())

    def test_private_boundaries(self):
        (self.raw / "outside.md").symlink_to(self.project / "course.json")
        with self.assertRaises(Problem):
            materials.index(self.raw, self.cache)
        with self.assertRaises(Problem):
            materials.index(self.raw, self.raw / "nested")

    def test_templates(self):
        board = board_lesson(load(PACKAGE.parent / "templates/board.json"))
        self.assertTrue(produce(board, Narrator(None), {}).timeline["events"])
        problems = import_table(PACKAGE.parent / "templates/exercises.csv")
        self.assertEqual(len(problems), 1)
        self.assertEqual(len(problems[0]["parts"]), 2)
        self.assertEqual(len(problems[0]["parts"][0]["fields"]), 2)
        write_json(
            self.project / "activities" / "order.json", {"title": "Stock", "slides": problems}
        )
        self.assertIn("order/rack/capacity", read_course(self.project).targets)


if __name__ == "__main__":
    unittest.main()
