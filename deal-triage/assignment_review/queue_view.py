"""Schedule exceptions from the authoritative CRM queue. No second matching engine."""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timezone


def need(test):
    if not test:
        raise ValueError("Invalid private queue")


def clock(raw):
    need(type(raw) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", raw))
    return datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def schedule(packet, slots, *, at=None):
    """Order by deadline across currencies. Money only breaks ties within one currency."""
    need(type(packet) is dict and packet.get("schema") == "branch-queue/1"
         and packet.get("authority") == "none" and packet.get("external_actions") == 0
         and packet.get("admission") in ("READY_FOR_REVIEW", "SITE_DISPUTE")
         and type(slots) is int and 0 <= slots <= 2500)
    snapshot, operator = packet["snapshot"], packet["operator"]
    need(re.fullmatch("[a-f0-9]{64}", snapshot) and re.fullmatch("[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", operator))
    items = packet["items"]
    need(type(items) is list and len(items) <= 100000)
    cut = clock(packet["as_of"])
    now = clock(at) if at else cut
    need(now >= cut)
    seen, pending, totals = set(), [], Counter()
    for row in items:
        ref, currency, n = row["reference"], row["currency"], row["exposure_minor"]
        need(re.fullmatch(r"deal-[0-9a-f]{16}", ref) and ref not in seen and row["owner"] == operator
             and type(n) is int and n >= 0 and currency in ("USD", "EUR", "GBP", "CAD")
             and row["state"] in ("HOLD", "ELIGIBLE") and re.fullmatch("[a-f0-9]{64}", row["view"])
             and re.fullmatch(r"[A-Z_]{2,64}", row["reason"]))
        seen.add(ref)
        if row["state"] == "HOLD":
            due = clock(row["due"])
            pending.append((due, currency, -n, ref, row["reason"], row["view"]))
            totals[currency] += n
    need(packet["state"] == ("HOLD" if pending else "REVIEW"))
    worklist = []
    for pos, (due, currency, amount, ref, why, view) in enumerate(sorted(pending)):
        worklist.append(dict(reference=ref, owner=operator, view=view, reason=why,
                             currency=currency, exposure_minor=-amount,
                             due=due.strftime("%Y-%m-%dT%H:%M:%SZ"), overdue=due < now,
                             assignment="REVIEW" if pos < slots else "WAITING"))
    return dict(schema="branch-worklist/1", snapshot=snapshot, as_of=at or packet["as_of"],
                authority="none", external_actions=0, state=packet["state"], operator=operator,
                held_by_currency=dict(totals), available=slots, allocated=min(len(pending), slots),
                waiting=max(0, len(pending)-slots), worklist=worklist)
