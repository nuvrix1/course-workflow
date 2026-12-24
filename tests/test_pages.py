"""Check the exact public tree and separation from local authoring data."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from courseflow.checks import MANIFEST, check_site, inventory
from courseflow.common import Problem, digest, file_hash
from tools import pages, release


class Pages(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.out = self.work / "public"

    def test_static_site(self):
        root = pages.ROOT
        summary = subprocess.check_output(
            [sys.executable, "-B", root / "tools/pages.py", self.out], cwd=self.work, text=True
        )
        self.assertEqual(list(self.work.iterdir()), [self.out])
        expected = {
            name: file_hash(root / "pages" / name) for name in ("index.html", "site.css", "site.js")
        }
        sources = release.admitted(root)
        for course in ("ece210", "ece313"):
            # Match the complete edition's local server, including its license notices.
            prefix = f"examples/{course}/"
            for name in sources:
                if name.startswith(prefix):
                    rel = name.removeprefix(prefix)
                    if rel in ("index.html", "LICENSE", "LICENSE-content.txt") or rel.startswith(
                        ("pages/", "media/", "assets/")
                    ):
                        expected[f"{course}/{rel}"] = file_hash(root / name)
            pilot = self.out / "pilots" / course
            record = inventory(pilot)
            self.assertEqual(record["id"], f"{course}-pilot")
            stats = check_site(pilot, checked=record)
            self.assertGreater(stats["films"], 0)
            self.assertEqual(stats["voiced"], 0)
            self.assertTrue({"LICENSE.txt", "CREDITS.txt", "index.html"} <= set(record["files"]))
            for name in (*record["files"], MANIFEST):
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

    def test_unlisted_pilot_dependency(self):
        # The checkout has the lesson. The compiler must see only its reviewed subset.
        prefix = "examples/pilots/ece210/"
        checks = {
            name: file_hash(pages.ROOT / name)
            for name in release.admitted(pages.ROOT)
            if name.startswith(prefix) and name != prefix + "activities/meter.json"
        }
        with self.assertRaisesRegex(Problem, "Missing input activities/meter.json"):
            pages.pilot(checks, "ece210", self.work, self.out)
        self.assertFalse(self.out.exists())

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
