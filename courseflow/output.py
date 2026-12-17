"""Verified staging, incremental file reuse, and portable deterministic archives."""

import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .checks import MANIFEST, PUBLIC_NAME, inventory
from .common import Problem, digest, require, save, write_json


@contextmanager
def exclusive(path):
    try:
        path.mkdir()
    except FileExistsError as e:
        raise Problem(f"Build lock exists at {path}. Check for a running build.") from e
    try:
        yield
    finally:
        path.rmdir()


class Output:
    """Build beside the destination. Never sweep an unmanaged output tree."""

    def __init__(self, dest, course):
        self.dest = dest
        self.course = course
        self.old, self.files = {}, {}
        self.order = []
        self.changed = self.reused = 0
        require(
            not dest.is_symlink() and (not dest.exists() or dest.is_dir()),
            "Choose a separate directory for the site",
        )
        if dest.exists() and any(dest.iterdir()):
            record = inventory(dest)
            require(
                record["id"] == course.data["id"], "Choose a new site directory for this course"
            )
            self.old = record["files"]
        self.stage = Path(tempfile.mkdtemp(dir=dest.parent, prefix=".course-build-"))

    def copy(self, name):
        path = self.stage / name
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(self.dest / name, path)
        except OSError:
            shutil.copy2(self.dest / name, path)
        self.reused += 1
        self.files[name] = self.old[name]
        self.order.append(name)

    def put(self, name, data):
        require(PUBLIC_NAME.fullmatch(name) and name not in self.files, f"Unexpected output {name}")
        raw = data if isinstance(data, bytes) else data.encode("utf-8")
        code = digest(raw)
        if self.old.get(name) == code:
            self.copy(name)
        else:
            save(self.stage / name, raw)
            self.files[name] = code
            self.order.append(name)
            self.changed += 1

    def manifest(self):
        record = {
            "format": "courseflow-1",
            "id": self.course.data["id"],
            "edition": self.course.data["edition"],
            "files": self.files,
        }
        write_json(self.stage / MANIFEST, record)
        return record

    def publish(self):
        if (
            self.old == self.files
            and inventory(self.dest)["edition"] == self.course.data["edition"]
        ):
            return
        with tempfile.TemporaryDirectory(dir=self.dest.parent, prefix=".course-swap-") as tmp:
            backup = Path(tmp) / "previous"
            if self.dest.exists():
                if self.old:
                    require(inventory(self.dest)["files"] == self.old, "Site changed during build")
                else:
                    require(not any(self.dest.iterdir()), "Site directory changed during build")
                os.replace(self.dest, backup)
            try:
                os.replace(self.stage, self.dest)
            except BaseException:
                if backup.exists():
                    os.replace(backup, self.dest)
                raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self.stage.exists():
            shutil.rmtree(self.stage)


def archive(root, files, target):
    require(
        not target.exists()
        and not target.is_symlink()
        and not target.resolve().is_relative_to(root.resolve()),
        "Choose a new archive path outside its inputs",
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "x", compression=ZIP_DEFLATED) as bundle:
        for name in sorted(files):
            member = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            member.compress_type = ZIP_DEFLATED
            bundle.writestr(member, (root / name).read_bytes())
