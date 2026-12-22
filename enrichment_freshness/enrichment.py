"""Measure usable enrichment time from two clocks and an explicit source roster."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from .local import Invalid, Record, decode, exact, integer, require

MAX = 2**53 - 1


def token(value: object) -> str:
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value))
    return str(value)


def measure(data: Record) -> Record:
    exact(data, "schema field sources quorum start_ms end_ms ttl_ms events")
    require(data["schema"] == "enrichment-window/1")
    field = token(data["field"])
    start = integer(data["start_ms"], 0, MAX)
    end = integer(data["end_ms"], start+1, MAX)
    ttl = integer(data["ttl_ms"], 1, MAX)
    names = data["sources"]
    require(isinstance(names, list) and 1 <= len(names) <= 16 and len({token(s) for s in names}) == len(names))
    need = integer(data["quorum"], 1, len(names))
    events = data["events"]
    require(isinstance(events, list) and len(events) <= 512)
    boundaries = {start, end}
    snapshots: dict[tuple[str, int], tuple] = {}
    repeats = 0
    for event in events:
        exact(event, "source revision observed_ms retrieved_ms state value_key")
        key = (token(event["source"]), integer(event["revision"], 1, MAX))
        obs = integer(event["observed_ms"], 0, MAX)
        known = integer(event["retrieved_ms"], obs, end-1)
        require(key[0] in names and event["state"] in ("OBSERVED", "WITHDRAWN"))
        if event["state"] == "OBSERVED":
            token(event["value_key"])
        else:
            require(event["value_key"] is None)
        body = (obs, event["state"], event["value_key"])
        if key in snapshots:
            require(snapshots[key] == body, "revision_conflict")
            repeats += 1
        snapshots[key] = body
        boundaries.update((known, obs+ttl))

    # Highest revision known at the interval start wins, including tombstones.
    # A late duplicate cannot move either the observation date or the deadline.
    edges = sorted(p for p in boundaries if start <= p <= end)
    ordered = iter(sorted(events, key=lambda e: e["retrieved_ms"]))
    pending = next(ordered, None)
    current: dict[str, Record] = {}
    spans: list[Record] = []
    totals: Counter[str] = Counter()
    gaps: list[list[int]] = []
    for left, right in zip(edges, edges[1:]):
        while pending and pending["retrieved_ms"] <= left:
            source = pending["source"]
            if source not in current or pending["revision"] > current[source]["revision"]:
                current[source] = pending
            pending = next(ordered, None)
        valid = [r for r in current.values() if r["state"] == "OBSERVED" and left < r["observed_ms"] + ttl]
        if any(r["state"] == "WITHDRAWN" for r in current.values()):
            state = "withdrawn"
        elif len({r["value_key"] for r in valid}) > 1:
            state = "conflict"
        elif len(valid) >= need:
            state = "usable"
        elif not current:
            state = "unseen"
        elif not valid:
            state = "stale"
        else:
            state = "insufficient"
        totals[state] += right-left
        if spans and spans[-1]["state"] == state:
            spans[-1]["end_ms"] = right
        else:
            spans.append(dict(start_ms=left, end_ms=right, state=state))
        if state != "usable":
            if gaps and gaps[-1][1] == left:
                gaps[-1][1] = right
            else:
                gaps.append([left, right])
    require(sum(totals.values()) == end-start)
    return dict(schema="enrichment-sla/1", field=field, authority="none", observation_ms=end-start,
                usable_ms=totals["usable"], usable_bps=10000*totals["usable"]//(end-start),
                duration_ms=dict(sorted(totals.items())), duplicates=repeats, interruptions=len(gaps),
                longest_unusable_ms=max((b-a for a, b in gaps), default=0), spans=spans)


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("window", type=Path)
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    try:
        with args.window.open("rb") as f:
            output = measure(decode(f.read(131073), 131072))
    except (Invalid, OSError, TypeError):
        cli.error("Check feed IDs, revisions, value keys and both clocks. Supply events retrieved before the end.")
    if args.json:
        print(json.dumps(output, indent=2))
    else:
        print(output["field"], "usable", output["usable_ms"], "of", output["observation_ms"], "ms")
        print("Longest interruption", output["longest_unusable_ms"], "ms")
        for span in output["spans"]:
            print(span["start_ms"], "to", span["end_ms"], span["state"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
