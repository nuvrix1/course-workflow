"""Check the exact public tree and separation from local authoring data."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from courseflow.assets import FONT_FILES
from courseflow.catalog import read_course
from courseflow.checks import MANIFEST, check_site, inventory
from courseflow.common import Problem, digest, file_hash, load, write_json
from courseflow.html import outline
from tools import pages, release


class Pages(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.out = self.work / "public"

    def check_preview(self, key, original):
        published = (self.out / key / "index.html").read_bytes()
        # The only change allowed is a block of sharing tags before the closing head.
        head, tail = original.split(b"</head>")
        added, rest = published.split(b"</head>")
        self.assertEqual(rest, tail)
        self.assertTrue(added.startswith(head))
        tags = added[len(head):].decode("utf-8")
        self.assertRegex(
            tags,
            r'\A(?:<meta (?:name="(?:description|twitter:[a-z:]+)"|property="og:[a-z_:]+") '
            r'content="[^"<>]+">\n)+\Z',
        )
        names = re.findall(r'(?:name|property)="([^"]+)"', tags)
        self.assertEqual(len(names), len(set(names)))
        self.assertIn(f'property="og:url" content="{pages.HOME}{key}/"', tags)
        return digest(published)

    def test_static_site(self):
        root = pages.ROOT
        summary = subprocess.check_output(
            [sys.executable, "-B", root / "tools/pages.py", self.out], cwd=self.work, text=True
        )
        self.assertEqual(list(self.work.iterdir()), [self.out])
        expected = {
            name: file_hash(root / "pages" / name)
            for name in ("index.html", "site.css", "site.js", "social-preview.png")
        }
        sources = release.admitted(root)
        for course in ("ece210", "ece313"):
            # Match the complete edition's local server, including its license notices.
            prefix = f"examples/{course}/"
            for name in sources:
                if name.startswith(prefix):
                    rel = name.removeprefix(prefix)
                    if rel in ("LICENSE", "LICENSE-content.txt") or rel.startswith(
                        ("pages/", "media/", "assets/")
                    ):
                        expected[f"{course}/{rel}"] = file_hash(root / name)
            for name in (course, f"pilots-{course}"):
                image = f"previews/{name}.png"
                expected[image] = file_hash(root / "pages" / image)
            original = (root / prefix / "index.html").read_bytes()
            expected[f"{course}/index.html"] = self.check_preview(course, original)
            pilot = self.out / "pilots" / course
            record = inventory(pilot)
            self.assertEqual(record["id"], f"{course}-pilot")
            project = read_course(root / "examples/pilots" / course)
            original = outline(project, {}, font=True).encode("utf-8")
            self.assertEqual(
                record["files"]["index.html"], self.check_preview(f"pilots/{course}", original)
            )
            stats = check_site(pilot, checked=record)
            self.assertGreater(stats["films"], 0)
            self.assertEqual(stats["voiced"], 0)
            self.assertTrue({"LICENSE.txt", "CREDITS.txt", "index.html"} <= set(record["files"]))
            for name, source in (
                ("assets/nunito.woff2", "assets/nunito.woff2"),
                ("assets/OFL.txt", "assets/nunito-OFL.txt"),
            ):
                self.assertEqual(record["files"][name], FONT_FILES[name])
                self.assertEqual((pilot / name).read_bytes(), (root / prefix / source).read_bytes())
            self.assertIn("assets/OFL.txt", (pilot / "CREDITS.txt").read_text(encoding="utf-8"))
            styles = ("engineering.css", "engineering-player.css", "engineering-practice.css")
            for style in styles:
                self.assertEqual(
                    record["files"]["assets/" + style], file_hash(root / "courseflow/web" / style)
                )
            for name in (*record["files"], MANIFEST):
                if name == "index.html" or name.startswith("pages/"):
                    html = (pilot / name).read_text(encoding="utf-8")
                    path = "assets/" if name == "index.html" else "../assets/"
                    for asset in (*styles, "nunito.woff2"):
                        self.assertIn(path + asset, html)
                if name != "assets/nunito.woff2":
                    self.assertNotIn(Path(name).suffix, (".wav", ".png", ".woff2"))
                expected[f"pilots/{course}/{name}"] = file_hash(pilot / name)

        actual = {}
        for item in self.out.rglob("*"):
            self.assertFalse(item.is_symlink())
            if item.is_file():
                self.assertEqual(item.stat().st_nlink, 1)
                actual[item.relative_to(self.out).as_posix()] = file_hash(item)
        self.assertEqual(actual, expected)
        self.assertEqual(json.loads(summary), {"files": len(actual), "site_sha256": digest(actual)})

    def test_social_preview_requires_reviewed_bytes(self):
        files = release.collect(pages.ROOT)
        images = [name for name in files if name.startswith("pages/") and name.endswith(".png")]
        self.assertEqual(len({files[name] for name in images}), 5)
        for name in images:
            missing = {k: v for k, v in files.items() if k != name}
            for changed in ({**files, name: "0" * 64}, missing):
                with self.subTest(name=name), self.assertRaisesRegex(Problem, re.escape(name)):
                    release.verify_editions(changed)

    def test_preview_escapes_title_and_rejects_ambiguous_heads(self):
        original = b'<head><title>"R" &amp; C</title></head><body></body>'
        published = pages.preview_index(original, "ece210")
        self.assertIn(b'property="og:title" content="&quot;R&quot; &amp; C"', published)
        for invalid in (published, b"<head></head>", original + original, original[:20]):
            with self.assertRaises(Problem):
                pages.preview_index(invalid, "ece210")

    def test_new_destination_outside_checkout(self):
        self.out.mkdir()
        for path in (self.out, pages.ROOT / "site-output"):
            with self.subTest(path=path), self.assertRaises(Problem):
                pages.build(path)
        self.assertFalse(any(self.out.iterdir()))

    def test_destination_links(self):
        alias = self.work / "alias"
        try:
            alias.symlink_to(self.out, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(Problem):
            pages.build(alias)
        self.out.mkdir()
        for path in (alias / "nested", alias / ".." / "new", self.work / "x/../alias/nested"):
            with self.subTest(path=path), self.assertRaises(Problem):
                pages.build(path)
        self.assertFalse(any(self.out.iterdir()))

    def test_no_linked_inputs_or_outputs(self):
        fixture = self.work / "fixture"
        fixture.write_bytes(b"reviewed")
        expected = {"index.html": file_hash(fixture)}
        self.out.mkdir()
        item = self.out / "index.html"
        for link in (item.hardlink_to, item.symlink_to):
            with self.subTest(link=link.__name__):
                try:
                    link(fixture)
                except OSError:
                    self.skipTest("Links unavailable")
                with self.assertRaises(Problem):
                    pages.verify(self.out, expected)
                with patch.object(pages, "ROOT", self.out), self.assertRaises(Problem):
                    pages.copy_checked(expected, "index.html", self.work / "copy")
                item.unlink()

    @staticmethod
    def pilot_checks():
        return {
            name: file_hash(pages.ROOT / name)
            for name in release.admitted(pages.ROOT)
            if name.startswith(("examples/pilots/ece210/", "courseflow/web/"))
            or name in {
                "examples/ece210/assets/nunito.woff2",
                "examples/ece210/assets/nunito-OFL.txt",
                "LICENSE",
            }
        }

    def test_unlisted_pilot_dependency(self):
        # The checkout has the lesson. The compiler must see only its reviewed subset.
        checks = self.pilot_checks()
        del checks["examples/pilots/ece210/activities/meter.json"]
        with self.assertRaisesRegex(Problem, "Missing input activities/meter.json"):
            pages.pilot(checks, "ece210", self.work, self.out)
        self.assertFalse(self.out.exists())

    def test_font_inputs_require_reviewed_bytes(self):
        checks = self.pilot_checks()
        folder = self.work / "examples/ece210/assets"
        folder.mkdir(parents=True)
        for path in ("nunito.woff2", "nunito-OFL.txt"):
            source = pages.ROOT / "examples/ece210/assets" / path
            (folder / path).write_bytes(source.read_bytes())
        for name in ("nunito.woff2", "nunito-OFL.txt"):
            source = "examples/ece210/assets/" + name
            original = (folder / name).read_bytes()
            (folder / name).write_bytes(b"edited")
            with self.subTest(name=name), patch.object(pages, "ROOT", self.work):
                with self.assertRaisesRegex(Problem, "Input changed"):
                    pages.pilot_font(checks, "ece210")
                with self.assertRaisesRegex(Problem, "Unexpected font"):
                    pages.pilot_font({**checks, source: digest(b"edited")}, "ece210")
            (folder / name).write_bytes(original)

    def test_altered_pilot_assets_rejected_even_with_updated_manifest(self):
        checks = self.pilot_checks()
        compile_course = pages.compile_course

        def altered(project, target, **options):
            report = compile_course(project, target, **options)
            asset = target / name
            asset.write_bytes(asset.read_bytes() + b"edited")
            record = load(target / MANIFEST)
            record["files"][name] = file_hash(asset)
            write_json(target / MANIFEST, record)
            return report

        with patch.object(pages, "compile_course", altered):
            for name, failure in (
                ("assets/nunito.woff2", "font or license"),
                ("assets/OFL.txt", "font or license"),
                ("assets/engineering.css", "Unreviewed player asset"),
            ):
                scratch = self.work / Path(name).name
                with self.subTest(name=name), self.assertRaisesRegex(Problem, failure):
                    pages.pilot(checks, "ece210", scratch, scratch / "site")

    def test_copies_only_reviewed_bytes(self):
        for checks in ({}, {"LICENSE": digest(b"changed")}):
            with self.assertRaises(Problem):
                pages.copy_checked(checks, "LICENSE", self.out)
        self.assertFalse(self.out.exists())

    def test_no_site_extras_or_edits(self):
        self.out.mkdir()
        path = self.out / "index.html"
        expected = {path.name: digest(b"reviewed")}
        path.write_bytes(b"edited")
        with self.assertRaises(Problem):
            pages.verify(self.out, expected)
        path.write_bytes(b"reviewed")
        extra = self.out / ".work"
        extra.write_bytes(b"scratch")
        with self.assertRaises(Problem):
            pages.verify(self.out, expected)
        extra.unlink()
        extra.mkdir()
        with self.assertRaises(Problem):
            pages.verify(self.out, expected)
