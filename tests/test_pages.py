"""Check the exact public tree and separation from local authoring data."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from courseflow.build import compile_course
from courseflow.checks import check_site, inventory
from courseflow.common import Problem, digest, file_hash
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
        image = f"{pages.HOME}previews/{key}.png"
        self.assertIn(f'property="og:image" content="{image}"', tags)
        self.assertIn(f'name="twitter:image" content="{image}"', tags)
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
            image = f"previews/{course}.png"
            expected[image] = file_hash(root / "pages" / image)
            original = (root / prefix / "index.html").read_bytes()
            expected[f"{course}/index.html"] = self.check_preview(course, original)

        for course in ("ece110", "math416"):
            source = root / "examples" / course / "site"
            for name in inventory(source)["files"]:
                if name not in ("index.html", "outline.csv"):
                    expected[f"{course}/{name}"] = file_hash(source / name)
            image = f"previews/{course}.png"
            expected[image] = file_hash(root / "pages" / image)
            original = (source / "index.html").read_bytes()
            expected[f"{course}/index.html"] = self.check_preview(course, original)

        self.assertFalse((self.out / "pilots").exists())
        self.assertEqual(
            {p.name for p in (self.out / "previews").iterdir()}, {f"{c}.png" for c in pages.COURSES}
        )
        actual = {}
        for item in self.out.rglob("*"):
            self.assertFalse(item.is_symlink())
            if item.is_file():
                self.assertEqual(item.stat().st_nlink, 1)
                actual[item.relative_to(self.out).as_posix()] = file_hash(item)
        self.assertEqual(actual, expected)
        self.assertEqual(json.loads(summary), {"files": len(actual), "site_sha256": digest(actual)})

    def test_reproduce_compiled_editions(self):
        for course, units, activities, questions, fields in (
            ("ece110", 14, 70, 182, 208), ("math416", 10, 60, 233, 267)
        ):
            with self.subTest(course=course):
                edition = pages.ROOT / "examples" / course
                output = self.work / course
                compile_course(edition / "source", output, strict=True)
                self.assertEqual(inventory(output), inventory(edition / "site"))
                result = check_site(output)
                self.assertEqual(result["activities"], activities)
                self.assertEqual(result["films"], 93 + units)
                self.assertEqual(result["questions"], questions)
                self.assertEqual(result["fields"], fields)
                self.assertEqual(result["voiced"], 0)
                for i in range(1, units + 1):
                    notes = (output / f"pages/u{i:02}-notes.html").read_text(encoding="utf-8")
                    self.assertIn(f'data-model-unit="{i}"', notes)
                    self.assertIn('src="../assets/models.js"', notes)
                    self.assertIn('href="../assets/models.css"', notes)
                self.assertIn("CC BY 4.0", (output / "CREDITS.txt").read_text(encoding="utf-8"))
                for path in inventory(output)["files"]:
                    self.assertFalse(path.endswith((".wav", ".mp4", ".png")))

    def test_compiled_editions_exclude_sources_and_recordings(self):
        self.assertEqual(pages.COMPILED, {"ece110", "math416"})
        for path in ("courseflow.json", "outline.csv", "source/course.json", "assets/profile.js",
                     "media/intro.wav", "media/intro.mp4", "figures/scan.png", "exam.pdf"):
            self.assertIsNone(pages.COMPILED_STATIC.fullmatch(path))

    def test_social_preview_requires_reviewed_bytes(self):
        files = release.collect(pages.ROOT)
        images = {name for name in files if name.startswith("pages/") and name.endswith(".png")}
        self.assertEqual(
            images,
            {"pages/social-preview.png", *(f"pages/previews/{c}.png" for c in pages.COURSES)},
        )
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

    def test_build_without_authoring_templates(self):
        root = self.work / "source"
        files = [f"pages/{name}" for name in pages.LANDING]
        for course in ("ece210", "ece313"):
            files.append(f"pages/previews/{course}.png")
            files.extend(f"examples/{course}/{name}" for name in pages.REQUIRED)
        for course in ("ece110", "math416"):
            files.append(f"pages/previews/{course}.png")
            files.extend(f"examples/{course}/site/{name}" for name in pages.COMPILED_REQUIRED)
        checks = {}
        for name in files:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((pages.ROOT / name).read_bytes())
            checks[name] = file_hash(path)

        with (
            patch.object(pages, "ROOT", root),
            patch.object(release, "collect", return_value=checks) as collect,
        ):
            result = pages.build(self.out)
        collect.assert_called_once_with(root)
        self.assertEqual(result["files"], len(files))
        self.assertEqual(set(pages.PREVIEWS), {"ece110", "ece210", "ece313", "math416"})

    def test_changed_preview_aborts_publication(self):
        checks = {
            f"pages/{name}": file_hash(pages.ROOT / "pages" / name) for name in pages.LANDING
        }
        checks["pages/previews/ece210.png"] = digest(b"changed")
        with patch.object(release, "collect", return_value=checks):
            with self.assertRaisesRegex(Problem, "Input changed"):
                pages.build(self.out)
        self.assertFalse(any(self.work.iterdir()))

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
