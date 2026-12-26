"""Cross-check resource calendars, queue isolation and exact dispatch on small graphs."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from simulate import POLICIES, allocate, calendar, load, rank, replay


def check_matching():
    workers = ("W1", "W2", "W3")
    # Enumerate all 512 three-by-three eligibility graphs and all legal assignments.
    for flags in product((0, 1), repeat=9):
        edges = [[w for k, w in enumerate(workers) if flags[i*3 + k]] for i in range(3)]
        feasible = []
        for assignment in product(*[[None, *options] for options in edges]):
            pairs = tuple((i, w) for i, w in enumerate(assignment) if w)
            if len(set(w for _, w in pairs)) == len(pairs):
                feasible.append(pairs)
        assert allocate("matching", edges) == min(feasible, key=rank)


def main():
    check_matching()
    plan = load(ROOT / "examples/stable.json")
    _, horizon, windows = calendar(plan)
    assert horizon == 180 and windows == {"W1": [[0, 100], [115, 180]], "W2": [[0, 180]], "W3": [[30, 180]]}
    # A local 02:00-03:00 spring shift vanishes. A fall 01:00-02:00 shift runs twice.
    spring = deepcopy(plan)
    spring["workers"][1]["shifts"] = [["2027-03-14", "02:00", "03:00"]]
    assert calendar(spring)[2]["W2"] == []
    fall = dict(spring, start="2027-11-07T05:00:00Z", end="2027-11-07T07:00:00Z",
                offsets=[dict(minutes=-240, **{"from": "2027-11-07T05:00:00Z"}),
                         dict(minutes=-300, **{"from": "2027-11-07T06:00:00Z"})])
    fall["workers"][1]["shifts"] = [["2027-11-07", "01:00", "02:00"]]
    assert calendar(fall)[2]["W2"] == [[0, 120]]
    holiday = calendar(dict(plan, holidays=["2027-03-14"]))[2]
    assert all(not v for v in holiday.values())
    jobs = [dict(lead=f"L{i}", arrival=0, ready=0, due=20, territory="T2", queue="Q3",
                 minutes=30, evidence=[f"E{i}"]) for i in range(1, 10)]
    for policy in POLICIES:
        result = replay(policy, jobs, windows, plan, horizon)
        rows = result["outcomes"]
        assert [r["start"] for r in rows if not r["unfinished"]] == [10, 40, 70, 115, 145]
        assert result["used_minutes"] == 150 and sum(r["unfinished"] for r in rows) == 4
        assert all(r["escalated"] and r["breached"] and r["evidence"] and r["reasons"] for r in rows)
        assert all(r["worker"] == "W1" and r["served_queue"] == "Q2" for r in rows if not r["unfinished"])
        assert all(r["wait"] == horizon for r in rows if r["unfinished"])
        for crew, batch in ((holiday, jobs), (windows, [dict(jobs[0], territory="T9")]),
                            (windows, [dict(jobs[0], queue="Q9")])):
            assert replay(policy, batch, crew, plan, horizon)["used_minutes"] == 0
    for broken in (dict(plan, workers=plan["workers"] * 2), dict(plan, offsets=[]),
                   dict(plan, escalate_after=True), dict(plan, spillover={"Q1": "Q1"})):
        try:
            calendar(broken)
        except ValueError:
            continue
        raise AssertionError("Invalid calendar accepted")
    print("PASS 512 eligibility graphs, DST gap and fold, absences, holiday, backlog and access")


if __name__ == "__main__":
    main()
