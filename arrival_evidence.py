"""Bind territory availability at each arrival to a reviewed wall-clock origin."""
import argparse
import csv
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff


def receipt(folder, origin, example):
    handoff.check(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)", origin)
                  and not origin.endswith("-00:00"), "ORIGIN")
    zero = datetime.fromisoformat(origin).astimezone(UTC)
    files = handoff.read_files(folder, example)
    states, arrivals = {}, []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "source"
        handoff.materialize(files, work)
        handoff.evaluate(work, {}, Path(tmp), arrival_states=states)
        with (work / "arrivals.csv").open(encoding="utf-8-sig", newline="") as src:
            for row in csv.DictReader(src, strict=True):
                key, ms = row["lead_ref"], int(row["received_ms"])
                instant = zero + timedelta(milliseconds=ms)
                arrivals.append(dict(id=key, received_ms=ms, state=states[key],
                                     arrived_at=instant.isoformat().replace("+00:00", "Z")))
    handoff.check(files == handoff.read_files(folder, example), "CHANGED_SOURCE")
    return dict(schema="arrival-evidence/1", origin=zero.isoformat().replace("+00:00", "Z"),
                mode="example" if example else "local", arrivals=arrivals,
                sources={k: hashlib.sha256(v).hexdigest() for k, v in files.items()},
                authority="none", external_actions=0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    options = p.add_mutually_exclusive_group(required=True)
    options.add_argument("--folder", type=Path, help="Reviewed territory.json and arrivals.csv")
    options.add_argument("--example", action="store_true")
    p.add_argument("--origin", required=True, help="Timestamp including seconds and UTC offset at received_ms = 0")
    p.add_argument("--save", type=Path, required=True, help="New private JSON file outside this project")
    args = p.parse_args()
    try:
        evidence = receipt(args.folder or handoff.ROOT, args.origin, args.example)
        handoff.save(args.save, evidence)
        print(json.dumps(dict(state="RECORDED", arrivals=len(evidence["arrivals"]),
                              authority="none", external_actions=0)))
    except (ValueError, KeyError, csv.Error, OSError, OverflowError, subprocess.SubprocessError):
        print(json.dumps(dict(state="INVALID", reason="Check the origin, source packet and new private path.")))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
