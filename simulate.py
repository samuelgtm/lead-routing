"""Compare two offline, non-preemptive queue policies on a fictional process extract."""
import argparse
from datetime import date, datetime, timedelta
from hashlib import sha256
import heapq
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handoff import check, save

SCENARIOS = ("base", "burst", "specialist_out", "minute_longer", "minute_shorter")
POLICIES = ("edf", "matching")


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def distinct(pairs):
    check(len(pairs) == len(dict(pairs)), "DUPLICATE")
    return dict(pairs)


def load(path):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= 4 * 1024**2, "INPUT")
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=distinct,
                      parse_constant=lambda _: check(False, "NUMBER"))


def shape(value, fields):
    check(type(value) is dict and value.keys() == set(fields.split()), "FIELDS")


def ident(value, prefix):
    check(type(value) is str and re.fullmatch(prefix + "[1-9][0-9]{0,5}", value), "ID")


def ids(values, prefix):
    check(type(values) is list and 0 < len(values) == len(set(values)), "IDS")
    for value in values:
        ident(value, prefix)


def instant(s):
    check(type(s) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00Z", s), "TIME")
    return datetime.fromisoformat(s)


def elapsed(end, start):
    return int((end - start).total_seconds() // 60)


def clock(s):
    if s == "24:00":
        return 1440
    check(type(s) is str and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", s), "CLOCK")
    return int(s[:2]) * 60 + int(s[3:])


def calendar(plan):
    """Compile dated local shifts to disjoint UTC minute intervals, including both sides of folds."""
    shape(plan, "schema fictional scope start end offsets holidays escalate_after spillover specialist workers")
    check(plan["schema"] == "staffing/1" and plan["fictional"] is True, "STAFFING")
    ident(plan["scope"], "S")
    zero = instant(plan["start"])
    horizon = elapsed(instant(plan["end"]), zero)
    check(0 < horizon <= 10080 and type(plan["escalate_after"]) is int
          and 1 <= plan["escalate_after"] <= 1440, "HORIZON")
    check(type(plan["spillover"]) is dict, "SPILLOVER")
    for src, dst in plan["spillover"].items():
        ident(src, "Q")
        ident(dst, "Q")
        check(src != dst, "LOOP")
    offsets = {}
    check(type(plan["offsets"]) is list and 1 <= len(plan["offsets"]) <= 16, "OFFSETS")
    for change in plan["offsets"]:
        shape(change, "from minutes")
        at, offset = elapsed(instant(change["from"]), zero), change["minutes"]
        check(0 <= at < horizon and at not in offsets and type(offset) is int and -720 <= offset <= 840,
              "OFFSET")
        offsets[at] = offset
    check(0 in offsets and type(plan["holidays"]) is list, "CALENDAR")
    for day in plan["holidays"]:
        check(date.fromisoformat(day).isoformat() == day, "HOLIDAY")
    wall = []
    for i in range(horizon):
        if i in offsets:
            offset = offsets[i]
        local = zero + timedelta(minutes=i + offset)
        wall.append((local.date().isoformat(), local.hour * 60 + local.minute))

    windows = {}
    check(type(plan["workers"]) is list and 1 <= len(plan["workers"]) <= 8, "CREW")
    for worker in plan["workers"]:
        shape(worker, "id territories queues shifts absences")
        key = worker["id"]
        ident(key, "W")
        check(key not in windows, "DUPLICATE_WORKER")
        ids(worker["territories"], "T")
        ids(worker["queues"], "Q")
        check(all(type(worker[k]) is list and len(worker[k]) <= 64 for k in ("shifts", "absences")), "LIMIT")
        shifts = {}
        for shift in worker["shifts"]:
            check(type(shift) is list and len(shift) == 3, "SHIFT")
            day, a, b = shift
            check(date.fromisoformat(day).isoformat() == day and clock(a) < clock(b), "SHIFT")
            shifts.setdefault(day, set()).update(range(clock(a), clock(b)))
        absent = set()
        for pair in worker["absences"]:
            check(type(pair) is list and len(pair) == 2, "ABSENCE")
            a, b = (elapsed(instant(v), zero) for v in pair)
            check(a < b, "ABSENCE")
            absent.update(range(max(a, 0), min(horizon, b)))
        intervals = windows[key] = []
        for i, (day, minute) in enumerate(wall):
            if day in plan["holidays"] or i in absent or minute not in shifts.get(day, ()):
                continue
            if intervals and intervals[-1][1] == i:
                intervals[-1][1] += 1
            else:
                intervals.append([i, i + 1])
    check(plan["specialist"] in windows, "SPECIALIST")
    return zero, horizon, windows


def demand(packet, plan, zero, horizon):
    shape(packet, "schema source evidence_digest events meetings cases authority external_actions")
    source = packet["source"]
    check(packet["schema"] == "process-events/1" and packet["authority"] == "none"
          and type(packet["external_actions"]) is int and packet["external_actions"] == 0
          and source["fictional"] is True and source["scope"] == plan["scope"]
          and source["schema"] == "inbound-history/1"
          and digest({k: v for k, v in packet.items() if k != "evidence_digest"}) == packet["evidence_digest"],
          "EXTRACT")
    check(type(source["cases"]) is list and type(packet["cases"]) is list
          and 1 <= len(source["cases"]) == len(packet["cases"]) <= 40, "SIZE")
    cases = {c["lead"]: c for c in source["cases"]}
    check(type(source["events"]) is list and len(source["events"]) <= 1000
          and all(e["scope"] == plan["scope"] for e in source["events"]), "SCOPE")
    withdrawn = {e["correction_of"] for e in source["events"] if e["event_type"] == "retract"}
    active = sorted((e for e in source["events"] if e["event_type"] not in ("retract", "meeting")
                     and e["event_id"] not in withdrawn), key=lambda e: e["occurred_at"])
    jobs = []
    for case in packet["cases"]:
        key = case["lead"]
        ident(key, "L")
        original = cases.pop(key)
        shape(original, "lead account opportunity territory minutes sla")
        check(digest(original) == digest({k: case[k] for k in original}), "DEMAND")
        ident(case["territory"], "T")
        for k in ("minutes", "sla"):
            check(type(case[k]) is int and 1 <= case[k] <= 1440, "MINUTES")
        arrival = case["arrived_at"]
        at = None if arrival is None else elapsed(instant(arrival), zero)
        check(at is None or 0 <= at < horizon, "ARRIVAL")
        check(type(case["missing"]) is list and
              case["confidence"] == ("low" if case["missing"] else "high"), "CONFIDENCE")
        ready = None
        if case["queue"] is not None:
            ident(case["queue"], "Q")
        if not case["missing"]:
            route = [e for e in active if e["leads"] == [key]]
            releases = [e for e in route if e["event_type"] in ("arrival", "transfer", "approval")]
            check(releases and releases[0]["event_type"] == "arrival"
                  and arrival == releases[0]["occurred_at"]
                  and case["ready_at"] == releases[-1]["occurred_at"]
                  and case["queue"] == releases[-1]["queue"] == route[-1]["queue"]
                  and case["queue"] is not None and route[-1]["event_type"] == "complete", "ROUTE")
            ready = elapsed(instant(case["ready_at"]), zero)
            check(at is not None and ready >= at, "RELEASE")
        check(type(case["evidence"]) is list, "EVIDENCE")
        for ref in case["evidence"]:
            ident(ref, "E")
        jobs.append(dict(lead=key, arrival=at, ready=ready, queue=case["queue"], territory=case["territory"],
                         minutes=case["minutes"], due=None if at is None else at + case["sla"],
                         evidence=case["evidence"]))
    return jobs


def allocate(policy, edges):
    """Solve one dispatch epoch exactly. Earlier positions represent earlier deadlines."""
    if policy == "edf":
        used, pairs = set(), []
        for i, workers in enumerate(edges):
            for worker in workers:
                if worker not in used:
                    pairs.append((i, worker))
                    used.add(worker)
                    break
        return pairs

    # Keep only the earliest feasible sequence per occupied worker set.
    states = {frozenset(): ()}
    for i, workers in enumerate(edges):
        for used, pairs in list(states.items()):
            for worker in workers:
                if worker in used:
                    continue
                new = used | {worker}
                candidate = pairs + ((i, worker),)
                if new not in states or rank(candidate) < rank(states[new]):
                    states[new] = candidate
    return min(states.values(), key=rank)


def rank(pairs):
    return -len(pairs), tuple(i for i, _ in pairs), pairs


def replay(policy, jobs, windows, plan, horizon):
    workers = {w["id"]: w for w in plan["workers"]}
    busy = dict.fromkeys(workers, 0)
    pending = {j["lead"]: j for j in jobs if j["ready"] is not None}
    wake = {a for shifts in windows.values() for a, _ in shifts}
    for job in pending.values():
        wake.update((job["ready"], job["arrival"] + plan["escalate_after"]))
    queue = list(wake)
    heapq.heapify(queue)
    schedule = {}
    trace = {j["lead"]: set() for j in jobs}

    def routes(job, now):
        original = job["queue"]
        yield original
        if now >= job["arrival"] + plan["escalate_after"] and original in plan["spillover"]:
            yield plan["spillover"][original]

    while queue and pending:
        now = heapq.heappop(queue)
        if now >= horizon:
            break
        ready = sorted((j for j in pending.values() if j["ready"] <= now),
                       key=lambda j: (j["due"], j["arrival"], j["lead"]))
        edges = []
        for job in ready:
            options = {}
            reasons = set()
            for w in sorted(workers):
                worker = workers[w]
                route = next((q for q in routes(job, now) if q in worker["queues"]), None)
                if not route or job["territory"] not in worker["territories"]:
                    continue
                if busy[w] > now:
                    reasons.add("queue_busy")
                elif not any(a <= now and now + job["minutes"] <= b for a, b in windows[w]):
                    reasons.add("calendar_no_slot")
                else:
                    options[w] = route
            if not options:
                trace[job["lead"]].update(reasons or {"queue_access"})
            edges.append(options)
        pairs = allocate(policy, edges)
        chosen = {i for i, _ in pairs}
        for i, job in enumerate(ready):
            if i not in chosen and edges[i]:
                trace[job["lead"]].add("queue_contention")
        for i, w in pairs:
            job = pending.pop(ready[i]["lead"])
            end = busy[w] = now + job["minutes"]
            schedule[job["lead"]] = (w, edges[i][w], now, end)
            heapq.heappush(queue, end)
    outcomes = []
    for job in jobs:
        key, arrival = job["lead"], job["arrival"]
        w, route, start, end = schedule.get(key, (None,) * 4)
        reasons = trace[key]
        if job["ready"] is None:
            reasons.add("missing_observation")
        elif job["ready"] > arrival:
            reasons.add("queue_prerequisite")
        if start is None and not reasons:
            reasons.add("calendar_horizon")
        wait = None if arrival is None else (horizon if start is None else start) - arrival
        outcomes.append(dict(**job, worker=w, served_queue=route, start=start, end=end, wait=wait,
                             breached=arrival is not None and (horizon if end is None else end) > job["due"],
                             unfinished=end is None, escalated=arrival is not None and job["ready"] is not None
                             and wait >= plan["escalate_after"], reasons=sorted(reasons or {"queue_service"})))
    return dict(policy=policy, available_minutes=sum(b-a for spans in windows.values() for a, b in spans),
                used_minutes=sum(r["minutes"] for r in outcomes if not r["unfinished"]), outcomes=outcomes)


def simulate(packet, plan):
    zero, horizon, windows = calendar(plan)
    jobs = demand(packet, plan, zero, horizon)
    scenarios = {}
    for name in SCENARIOS:
        crew, batch = dict(windows), jobs
        if name == "specialist_out":
            crew[plan["specialist"]] = []
        elif name == "burst":
            batch = jobs + [dict(j, lead=j["lead"] + "-copy") for j in jobs]
        elif name.startswith("minute_"):
            delta = 1 if name == "minute_longer" else -1
            batch = [dict(j, minutes=max(1, j["minutes"] + delta)) for j in jobs]
        plans = {p: replay(p, batch, crew, plan, horizon) for p in POLICIES}
        scenarios[name] = dict(windows=crew, demand_digest=digest(batch), **plans)
    return dict(schema="staffing-replay/1", events_digest=digest(packet), staffing_digest=digest(plan),
                scope=plan["scope"], origin=plan["start"], horizon=horizon, scenarios=scenarios,
                policy_revision="dispatch/1", authority="none", external_actions=0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("events", "staffing", "save"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    try:
        result = simulate(load(args.events), load(args.staffing))
        check(not any((d / ".git").exists() for d in args.save.absolute().parents), "PRIVATE_OUTPUT")
        save(args.save, result)
        print(json.dumps(dict(state="SIMULATED", scenarios=len(SCENARIOS), authority="none", external_actions=0)))
    except (ValueError, OSError, TypeError, KeyError, OverflowError, RecursionError, AttributeError):
        print(json.dumps(dict(state="INVALID", authority="none", external_actions=0)))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
