"""Relate fallback arrivals to an independently prepared review queue."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import handoff

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "deal-triage"))
from assignment_review.queue_view import schedule

OWNER = "Routing and territory operations"
DEFAULT = {"at": "2026-12-01T15:01:00Z", "slots": "1"}
CONTROLS = {"at": "UTC review time, YYYY-MM-DDTHH:MM:SSZ", "slots": "Staffed review slots, 0 through 2500"}
INPUTS = {"arrivals.csv": "examples/arrivals.csv", "territory.json": "examples/territory.json",
          "branch-queue.json": "deal-triage/examples/branch-queue.json", "review-links.csv": "examples/review-links.csv"}


def evaluate(folder, params):
    if not re.fullmatch(r"0|[1-9][0-9]{0,3}", params["slots"]) or not params["at"]:
        return dict(state="INVALID", reason="CONTROLS", next="Set staffed slots and the review time.")
    arrivals = {}
    try:
        coverage = handoff.evaluate(folder, {}, folder, arrival_states=arrivals)
        queue = json.loads((folder / "branch-queue.json").read_text(encoding="utf-8-sig"))
        work = schedule(queue, int(params["slots"]), at=params["at"])
    except (ValueError, TypeError, KeyError, handoff.Stop) as error:
        return dict(state="UNVERIFIED" if str(error) in ("SCOPE_UNPROVEN", "INCOMPLETE") else "INVALID",
                    reason="ARRIVALS_OR_QUEUE", next="Check the arrival window, queue, review time and capacity.")
    held = {row["reference"]: row for row in work["worklist"]}
    fallback = {lead for lead, state in arrivals.items() if state != "usable"}
    seen, linked = set(), set()
    with (folder / "review-links.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != ["lead_ref", "reference", "snapshot"]:
            return dict(state="INVALID", reason="HEADERS", next="Restore the review link header.")
        for number, row in enumerate(rows, 2):
            if (len(row) != 3 or row[0] in seen or row[0] not in fallback or row[1] not in held
                    or row[2] != work["snapshot"]):
                return dict(state="UNVERIFIED", reason="LINK_MISMATCH", row=number,
                            next="Check the unique fallback lead, held case and exact queue snapshot.")
            seen.add(row[0])
            linked.add(row[1])
    money = Counter()
    for ref in linked:
        item = held[ref]
        money[item["currency"]] += item["exposure_minor"]
    waiting = [held[ref] for ref in linked if held[ref]["assignment"] == "WAITING"]
    facts = dict(coverage["facts"], linked_arrivals=len(seen), unmatched_arrivals=len(fallback - seen),
                 distinct_linked_cases=len(linked), linked_exposure_minor=dict(money),
                 linked_cases_staffed=len(linked) - len(waiting), linked_cases_waiting=len(waiting),
                 overdue_linked_without_reviewer=sum(row["overdue"] for row in waiting),
                 other_held_cases=len(held) - len(linked))
    return dict(state="HOLD" if fallback or held else "REVIEW", facts=facts,
                next="Escalate waiting cases, check unmatched arrivals and retain original deadlines."
                     if fallback or held else "Confirm territory evidence with the owner.")
