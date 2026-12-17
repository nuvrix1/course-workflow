"""A small private, append-only cost ledger for optional authoring models.

The toolkit never calls a language model. Record measured external usage or
reserve a conservative upper bound before running a separate authoring tool.
"""

import json
from decimal import Decimal, InvalidOperation

from .common import PACKAGE, Problem, require, separate, serial, slug
from .output import exclusive

LANES = ("development", "validation")


def read_events(path):
    if not path.exists():
        return []
    require(path.is_file() and not path.is_symlink(), "Use an ordinary private ledger file")
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def summarize(events, target, ceiling):
    require(
        target is None
        and ceiling is None
        or type(target) is int
        and type(ceiling) is int
        and 0 <= target <= ceiling,
        "Use a target within the validation ceiling",
    )
    spent = {}
    ids = set()
    for lane in LANES:
        spent[lane] = {
            "input": 0,
            "cached_input": 0,
            "output": 0,
            "total": 0,
            "reserved": 0,
            "usd": Decimal(0),
            "unpriced": 0,
        }
    pending = {}
    for event in events:
        require(
            isinstance(event, dict) and {"lane", "task", "kind"} <= event.keys(),
            "Incomplete ledger entry",
        )
        lane = event["lane"]
        require(lane in LANES, "Unknown accounting lane")
        task = slug(event["task"])
        key = (lane, task)
        category = event["kind"]
        bucket = spent[lane]
        if category == "reserve":
            require(
                key not in ids
                and key not in pending
                and type(event.get("tokens")) is int
                and event["tokens"] > 0,
                "Use a new task ID and a positive reservation",
            )
            pending[key] = event["tokens"]
            bucket["reserved"] += event["tokens"]
            continue
        require(category in ("record", "cancel") and key not in ids, "Use a fresh task ID")
        ids.add(key)
        if category == "cancel":
            require(key in pending, "There is no reservation to cancel")
        bucket["reserved"] -= pending.pop(key, 0)
        if category == "record":
            require(
                all(
                    type(event.get(k)) is int and event[k] >= 0
                    for k in ("input", "cached_input", "output")
                ),
                "Token counts must be nonnegative integers",
            )
            require(event["cached_input"] <= event["input"], "Cached tokens are part of input")
            for k in ("input", "cached_input", "output"):
                bucket[k] += event[k]
            bucket["total"] += event["input"] + event["output"]
            if event.get("usd") is None:
                bucket["unpriced"] += 1
            else:
                try:
                    cost = Decimal(str(event["usd"]))
                except InvalidOperation as e:
                    raise Problem("Supply a nonnegative price in USD") from e
                require(
                    cost.is_finite() and 0 <= cost <= Decimal("1e12"),
                    "Supply a nonnegative price in USD",
                )
                bucket["usd"] += cost
    for lane in LANES:
        spent[lane]["usd"] = str(spent[lane]["usd"])
    accounted = spent["validation"]["total"] + spent["validation"]["reserved"]
    return {
        **spent,
        "target": target,
        "ceiling": ceiling,
        "target_remaining": target - accounted if target is not None else None,
        "ceiling_remaining": ceiling - accounted if ceiling is not None else None,
    }


def ledger(path, *, target=None, ceiling=None, event=None):
    separate(PACKAGE.parent, path)
    require(
        path.suffix == ".jsonl" and not path.is_symlink(), "Keep the private ledger in a JSONL file"
    )
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with exclusive(path.with_suffix(".lock")):
        prior = read_events(path)
        # Once chosen, limits travel with the log. Omitting a flag cannot reset them.
        limits = [e["limits"] for e in prior if isinstance(e, dict) and "limits" in e]
        if limits:
            saved = limits[0]
            require(
                isinstance(saved, dict)
                and set(saved) == {"target", "ceiling"}
                and all(v == saved for v in limits),
                "Inconsistent ledger limits",
            )
            require(
                (target is None or target == saved["target"])
                and (ceiling is None or ceiling == saved["ceiling"]),
                "This ledger already has different validation limits",
            )
            target, ceiling = saved["target"], saved["ceiling"]
        elif ceiling is not None:
            if target is None:
                target = ceiling
            if event:
                event = {**event, "limits": {"target": target, "ceiling": ceiling}}
        report = summarize(prior + ([event] if event else []), target, ceiling)
        if event:
            if event["kind"] == "reserve" and event["lane"] == "validation":
                require(ceiling is not None, "Set --ceiling on the first validation reservation")
                require(report["ceiling_remaining"] >= 0, "Reservation exceeds validation ceiling")
            with path.open("a", encoding="utf-8") as f:
                f.write(serial(event) + "\n")
    return report
