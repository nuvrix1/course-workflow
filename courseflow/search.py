"""Private per-passage term counts for choosing small authoring packets.

Keep this disposable index next to the extracted material. A changed source
invalidates only passages that gained or lost their last occurrence.
"""

import re
import sqlite3
from collections import Counter
from contextlib import closing
from math import log1p

from .common import Problem, digest, file_hash, inside, require


def words(text):
    return re.findall(r"\w+", text.casefold())


def verified(workspace, ref):
    data = inside(workspace, f"chunks/{ref}.txt").read_bytes()
    require(digest(data) == ref, "A private excerpt changed. Re-index the original file.")
    return data.decode()


def update(workspace, current):
    path = workspace / "chunks" / "lookup.sqlite"
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    for suffix in ("", "-journal", "-shm", "-wal"):
        candidate = path.with_name(path.name + suffix)
        require(
            not candidate.is_symlink()
            and (
                not candidate.exists() or (candidate.is_file() and candidate.stat().st_nlink == 1)
            ),
            "Keep the private search index in ordinary files",
        )
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, ref TEXT UNIQUE)")
        db.execute("""CREATE TABLE IF NOT EXISTS counts (
            chunk INTEGER REFERENCES chunks ON DELETE CASCADE, term TEXT, weight INTEGER,
            PRIMARY KEY(chunk, term)) WITHOUT ROWID""")
        prior = {r[0] for r in db.execute("SELECT ref FROM chunks")}
        drop = prior - current
        add = current - prior
        if drop:
            db.executemany("DELETE FROM chunks WHERE ref=?", ((ref,) for ref in sorted(drop)))
        for ref in sorted(add):
            hits = Counter(words(verified(workspace, ref)))
            key = db.execute("INSERT INTO chunks(ref) VALUES(?)", (ref,)).lastrowid
            db.executemany(
                "INSERT INTO counts VALUES(?,?,?)",
                ((key, term, min(count, 4)) for term, count in hits.items()),
            )
        db.execute("CREATE INDEX IF NOT EXISTS lookup ON counts(term,chunk,weight)")
    return {"sha256": file_hash(path), "indexed": len(add), "removed": len(drop)}


def ranked(workspace, expected, focus, total):
    """Prefer distinctive terms, cap repetition and break ties reproducibly."""
    terms = sorted(set(words(focus)))
    require(terms, "Use at least one search term or specify --ids")
    path = inside(workspace, "chunks/lookup.sqlite")
    require(file_hash(path) == expected, "Re-index the materials before searching")
    scores = Counter()
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        for term in terms:
            hits = db.execute(
                "SELECT ref,weight FROM counts JOIN chunks ON chunk=id WHERE term=?", (term,)
            ).fetchall()
            if hits:
                rarity = log1p((total - len(hits) + 0.5) / (len(hits) + 0.5))
                for ref, weight in hits:
                    scores[ref] += weight * rarity
    return sorted(scores, key=lambda ref: (-scores[ref], ref))


def storage_error(error):
    return Problem(f"Check the private search index or use a fresh review folder ({error})")
