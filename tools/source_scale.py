"""Generate private test materials, request a focused packet, and measure reuse."""

import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from courseflow.common import load
from courseflow.materials import index, packet


def source(index, rows):
    return "".join(
        f"At stop {i}, packing line bay{index} dispatches {(index + 3 * i) % 47 + 3} loads. "
        f"Each load carries {(i * 13 + index) % 19 + 2} boxes. Two pallets return empty. "
        "Predict the number of boxes leaving the bay. Explain whether the return trip "
        "changes the calculation. Check the units by comparing the shipment with a second count. "
        "Test the rule when there are no loads.\n"
        for i in range(rows)
    )


def run(root, files, rows):
    materials, workspace = root / "inputs", root / "private"
    materials.mkdir()
    for n in range(files):
        (materials / f"line-{n}.txt").write_text(source(n, rows), encoding="utf-8", newline="\n")
    target = files // 2
    original = materials / f"line-{target}.txt"
    duplicate = materials / "second-copy.txt"
    duplicate.write_bytes(original.read_bytes())
    result = {"source_bytes": sum(p.stat().st_size for p in materials.iterdir()), "api_tokens": 0}

    def timed(label, method, *args, **kwargs):
        start = perf_counter()
        result[label] = method(*args, **kwargs)
        result[label]["seconds"] = round(perf_counter() - start, 4)
        return result[label]

    cold = timed("cold", index, materials, workspace)
    hot = timed("unchanged", index, materials, workspace)
    if cold["issues"] or hot.get("files_reused") != files + 1 or not cold.get("duplicates"):
        raise RuntimeError("Expected complete reuse and at least one duplicate")
    focused = workspace / "selected.json"

    def select(label):
        return timed(
            label, packet, workspace, focused, f"bay{target} dispatches", limit=12000, count=3
        )

    first = select("selection")
    if select("repeated")["changed"]:
        raise RuntimeError("The same packet changed")
    rows_selected = load(focused)["passages"]
    if first["utf8_bytes"] > 12000 or not all(
        f"bay{target} " in r["text"] and len(r["ids"]) == 2 for r in rows_selected
    ):
        raise RuntimeError("The selection lost a target or merged its source IDs")
    duplicate.write_text("Only the latest shipment is now certified.", encoding="utf-8")
    edit = timed("one_edit", index, materials, workspace)
    if edit["files_read"] != 1 or edit["files_reused"] != files:
        raise RuntimeError("Unnecessary re-extraction")
    after = workspace / "edited.json"
    timed("changed_focus", packet, workspace, after, "certified")
    if "certified" not in load(after)["passages"][0]["text"]:
        raise RuntimeError("Missing the edited text")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=int, default=25)
    parser.add_argument("--rows", type=int, default=40)
    args = parser.parse_args()
    if args.files < 2 or args.rows < 1:
        parser.error("Use at least two files and one row")
    with TemporaryDirectory() as folder:
        print(json.dumps(run(Path(folder), args.files, args.rows), indent=2))
