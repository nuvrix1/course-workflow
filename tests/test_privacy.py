"""Checks for the boundary between private authoring data and public bytes."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow import packs
from courseflow.build import compile_course
from courseflow.checks import check_site, inventory
from courseflow.common import EXAMPLES, Problem, digest, load, write_json
from courseflow.voice import wav

try:
    from PIL import Image, PngImagePlugin
except ImportError:
    Image = None


class Delivery(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "site"
        self.project = EXAMPLES / "starter"

    def test_edited_file_and_extras_rejected(self):
        compile_course(self.project, self.out)
        dest = self.out / "assets/course.css"
        dest.write_text("test")
        with self.assertRaisesRegex(Problem, "changed"):
            check_site(self.out)
        with self.assertRaisesRegex(Problem, "changed"):
            compile_course(self.project, self.out)
        self.assertEqual(dest.read_text(), "test")

    def test_unreferenced_generated_file(self):
        compile_course(self.project, self.out)
        m = self.out / "courseflow.json"
        info = load(m)
        (self.out / "media/a.vtt").write_text("EXTRA")
        info["files"]["media/a.vtt"] = digest(b"EXTRA")
        write_json(m, info)
        with self.assertRaisesRegex(Problem, "Unreferenced"):
            check_site(self.out)

    def test_packs_reject_hidden_content(self):
        archive = self.root / "mixed.zip"
        with ZipFile(archive, "w") as z:
            z.writestr("logs/test.txt", "example private log")
        with self.assertRaisesRegex(Problem, "Unexpected"):
            packs.open_pack(archive)
        with ZipFile(archive, "w") as z:
            z.writestr("speech/" + "a" * 64 + ".json", "{}")
            z.writestr("speech/" + "b" * 64 + ".wav", b"")
        with self.assertRaisesRegex(Problem, "Mismatched"):
            packs.open_pack(archive)
        with ZipFile(archive, "w") as z:
            z.writestr("CREDITS.txt", "Unreviewed notes")
        with self.assertRaisesRegex(Problem, "notices"):
            packs.open_pack(archive)
        payload = wav(bytes(4800))
        k = "a" * 64
        levels = {"lufs": -20, "peak_db": -3}
        h = digest(payload)
        info = {
            "sha256": h,
            "levels": levels,
            "duration": 100,
            "words": [10],
            "timing": digest([k, [10], 100, levels, h]),
        }
        self.assertEqual(packs.validate(k, info, payload).duration, 100)
        with self.assertRaisesRegex(Problem, "metadata"):
            packs.validate(k, {**info, "author": "hidden"}, payload)
        with self.assertRaises(Problem):
            packs.validate(k, info, payload[:-10])

    def test_cache_corruption_forces_repair(self):
        cache = self.root / "cache"
        compile_course(self.project, self.out, cache=cache)
        clean = inventory(self.out)
        path = cache / "graph.json"
        record = load(path)
        record["order"]["files"] = {"../x": "wrong"}
        write_json(path, record)
        (cache / "page-checks.json").write_text("{")
        refreshed = compile_course(self.project, self.out, cache=cache)
        self.assertEqual(refreshed["totals"]["activities_built"], 1)
        self.assertEqual(refreshed["totals"]["pages_reused"], 0)
        self.assertEqual(inventory(self.out), clean)

    @unittest.skipIf(Image is None, "Pillow extra")
    def test_raster_metadata_removed(self):
        import shutil

        project = self.root / "input"
        shutil.copytree(self.project, project)
        image = project / "diagram-private.png"
        fields = PngImagePlugin.PngInfo()
        fields.add_text("Needs-review", "WITHHELD")
        Image.new("RGB", (100, 50), "gray").save(image, pnginfo=fields)
        doc = load(project / "course.json")
        doc["figures"] = {
            "view": {
                "file": image.name,
                "alt": "A shaded region.",
                "credit": "Original illustration",
                "rights": "owned",
            }
        }
        write_json(project / "course.json", doc)
        activity = project / "activities/order.json"
        d = load(activity)
        d["slides"][0]["figure"] = "view"
        write_json(activity, d)
        compile_course(project, self.out)
        self.assertEqual(len(list((self.out / "figures").glob("*.png"))), 1)
        for p in self.out.rglob("*"):
            if p.is_file():
                data = p.read_bytes()
                self.assertNotIn(b"WITHHELD", data)
                self.assertNotIn(image.name.encode(), data)

        # A figure can change the givens even when its filename stays the same.
        import re

        def versions():
            return re.findall('data-version="(.*?)"', (self.out / "pages/order.html").read_text())

        initial = versions()
        self.assertEqual(len(initial), 2)
        Image.new("RGB", (100, 50), "white").save(image)
        compile_course(project, self.out)
        self.assertTrue(all(a != b for a, b in zip(initial, versions(), strict=True)))
        edited = versions()
        d["title"] = "New activity title"
        write_json(activity, d)
        compile_course(project, self.out)
        self.assertEqual(edited, versions())
