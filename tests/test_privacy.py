"""Checks for the boundary between private authoring data and public bytes."""

import io
import shutil
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from courseflow import packs
from courseflow.__main__ import run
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
        k, info, payload = self.silent_fixture()
        self.assertEqual(packs.validate(k, info, payload).duration, 100)
        with self.assertRaisesRegex(Problem, "metadata"):
            packs.validate(k, {**info, "author": "hidden"}, payload)
        with self.assertRaises(Problem):
            packs.validate(k, info, payload[:-10])

    @staticmethod
    def silent_fixture():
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
        return k, info, payload

    def test_readings_use_only_the_reviewed_course_notice(self):
        project = self.root / "input"
        cache = self.root / "cache"
        shutil.copytree(self.project, project)
        notice = "Tiles by Workshop contributors.\nAdapted under CC BY 4.0."
        catalog = project / "course.json"
        write_json(catalog, {**load(catalog), "contentNotice": notice})
        compile_course(project, self.out, cache=cache)
        report = load(cache / "report.json")
        self.assertEqual(report["contentNotice"], notice)
        self.assertIn(notice, (self.out / "CREDITS.txt").read_text(encoding="utf-8"))

        # Build reports can contain private context. Only the notice belongs in credits.
        key, info, payload = self.silent_fixture()
        write_json(cache / "speech" / f"{key}.json", info)
        (cache / "speech" / f"{key}.wav").write_bytes(payload)
        report.update(takes=[key], warnings=["WITHHELD"], internal="WITHHELD")
        write_json(cache / "report.json", report)
        archive = self.root / "readings.zip"
        packs.export(cache, archive)
        self.assertEqual(packs.open_pack(archive, notice), {})
        folder = self.root / "extracted"
        with ZipFile(archive) as bundle:
            credits = bundle.read("CREDITS.txt").decode()
            self.assertIn(notice, credits)
            self.assertIn("Kokoro", credits)
            self.assertNotIn("WITHHELD", credits)
            self.assertNotIn("example readings", credits)
            self.assertEqual(len(bundle.namelist()), 4)
            bundle.extractall(folder)
        packs.check_extracted_notices(folder, notice)
        for source in (archive, folder):
            with self.subTest(source=source.name), self.assertRaisesRegex(Problem, "notices"):
                compile_course(self.project, self.out, takes=source)
        (folder / "CREDITS.txt").write_text(credits + "Unreviewed notes")
        with self.assertRaisesRegex(Problem, "notices"):
            packs.check_extracted_notices(folder, notice)

        # The original demo and packs exported before project notices remain compatible.
        del report["contentNotice"]
        write_json(cache / "report.json", report)
        old = self.root / "old.zip"
        packs.export(cache, old)
        self.assertEqual(packs.open_pack(old, notice), {})
        demo = load(EXAMPLES / "demo/course.json")["contentNotice"]
        self.assertEqual(packs.notices(demo), packs.notices())

    def test_legacy_license_keeps_credit_checks(self):
        notice = "Tile exercises by the workshop team."
        current = packs.notices(notice)
        license_bytes = current["LICENSE.txt"]
        for credit in (b"Circuits and Signals contributors", b"Engineering Probability contributors"):
            line = b"Copyright (c) 2026 " + credit + b"\n"
            self.assertIn(line, license_bytes)
            license_bytes = license_bytes.replace(line, b"")
        self.assertEqual(digest(license_bytes), packs.LEGACY_LICENSE)
        legacy = {**current, "LICENSE.txt": license_bytes}
        packs.check_notices(legacy, notice)
        self.assertEqual(legacy["LICENSE.txt"], license_bytes)
        for change in (
            {"LICENSE.txt": license_bytes + b"edited"},
            {"CREDITS.txt": b"edited"},
        ):
            with self.assertRaisesRegex(Problem, "notices"):
                packs.check_notices({**legacy, **change}, notice)
        with self.assertRaisesRegex(Problem, "notices"):
            packs.check_notices({"LICENSE.txt": license_bytes}, notice)

    def test_pack_notice_rejects_private_or_invalid_fields(self):
        for notice in (
            "Source file:///tmp/notes",
            "Source ~/notes",
            "Sources %2Ftmp%2Fnotes",
            "C:\\drafts\\notes",
            "Draft\x00text",
            "x" * 200_000,
            {"path": "hidden"},
        ):
            with self.subTest(kind=type(notice)), self.assertRaises(Problem):
                packs.notices(notice)

    def test_private_paths_rejected_in_site_and_archive_credits(self):
        project = self.root / "input"
        shutil.copytree(self.project, project)
        catalog = project / "course.json"
        doc = load(catalog)
        doc["contentNotice"] = "Tiles · CC BY 4.0 https://example.invalid/tiles"
        write_json(catalog, doc)
        compile_course(project, self.out, strict=True)
        original = inventory(self.out)
        for notice in (
            "Draft file:///tmp/WITHHELD",
            "Draft (%2Ftmp%2FWITHHELD)",
            "Draft https://user:" + "WITHHELD" + "@example.invalid/",
        ):
            write_json(catalog, {**doc, "contentNotice": notice})
            with self.assertRaisesRegex(Problem, "contentNotice") as error:
                compile_course(project, self.out, strict=True)
            self.assertNotIn("WITHHELD", str(error.exception))
            self.assertEqual(inventory(self.out), original)
            with self.assertRaisesRegex(Problem, "contentNotice"):
                packs.notices(notice)

        # A previously built site can have valid hashes but contain an unsafe notice.
        data = b"Unpublished draft ~/WITHHELD"
        (self.out / "CREDITS.txt").write_bytes(data)
        original["files"]["CREDITS.txt"] = digest(data)
        write_json(self.out / "courseflow.json", original)
        with self.assertRaisesRegex(Problem, "CREDITS.txt"):
            check_site(self.out)
        target = self.root / "site.zip"
        with self.assertRaisesRegex(Problem, "CREDITS.txt"):
            run(Namespace(action="pack", site=self.out, archive=target))
        self.assertFalse(target.exists())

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
        project = self.root / "input"
        shutil.copytree(self.project, project)
        image = project / "diagram-private.png"
        fields = PngImagePlugin.PngInfo()
        fields.add_text("Needs-review", "WITHHELD")
        pixels = Image.new("RGBA", (100, 50), "gray")
        pixels.putpixel((0, 0), (25, 88, 123, 0))
        pixels.putpixel((1, 0), (25, 88, 123, 1))
        pixels.save(image, pnginfo=fields)
        doc = load(project / "course.json")
        doc["figures"] = {
            "view": {
                "file": image.name,
                "alt": "A shaded region.",
                "credit": "Illustration /tmp/WITHHELD",
                "rights": "owned",
            }
        }
        write_json(project / "course.json", doc)
        activity = project / "activities/order.json"
        d = load(activity)
        d["slides"][0]["figure"] = "view"
        write_json(activity, d)
        with self.assertRaisesRegex(Problem, "credit for figure view"):
            compile_course(project, self.out, strict=True)
        self.assertFalse(self.out.exists())
        doc["figures"]["view"]["credit"] = "Original illustration"
        write_json(project / "course.json", doc)
        compile_course(project, self.out)
        (published,) = (self.out / "figures").glob("*.png")
        target = self.root / "site.zip"
        run(Namespace(action="pack", site=self.out, archive=target))
        with ZipFile(target) as bundle:
            data = bundle.read(published.relative_to(self.out).as_posix())
            self.assertEqual(data, published.read_bytes())
            self.assertNotIn(b"WITHHELD", bundle.read("CREDITS.txt"))
        with Image.open(io.BytesIO(data)) as exported:
            self.assertEqual(exported.getpixel((0, 0)), (0, 0, 0, 0))
            self.assertEqual(exported.getpixel((1, 0)), (25, 88, 123, 1))
            self.assertEqual(exported.getpixel((2, 0)), pixels.getpixel((2, 0)))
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
