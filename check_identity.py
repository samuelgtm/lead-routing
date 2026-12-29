"""Two fictional Juniper arrivals share one confirmed case through reassignment."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import paired_review
from transfer import transfer


def combined(queue, leads):
    # Keep the example territory clock. Only the two fallback arrivals are in scope.
    ref = queue["items"][0]["reference"]
    links = "".join(f"{lead},{ref},{queue['snapshot']}\n" for lead in leads)
    files = {
        "arrivals.csv": "lead_ref,received_ms\nL4,4000\nL5,4200\n",
        "review-links.csv": "lead_ref,reference,snapshot\n" + links,
        "branch-queue.json": json.dumps(queue),
    }
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        territory = ROOT / paired_review.INPUTS["territory.json"]
        (folder / "territory.json").write_bytes(territory.read_bytes())
        for name, content in files.items():
            (folder / name).write_text(content, encoding="utf-8", newline="")
        return paired_review.evaluate(folder, paired_review.DEFAULT)


def main():
    before = json.loads((ROOT / paired_review.INPUTS["branch-queue.json"]).read_text(encoding="utf-8"))
    current = deepcopy(before)
    current.update(operator="east-review", grant_revision=before["grant_revision"] + 1)
    current["items"][0].update(owner=current["operator"], view="b" * 64)
    case, = before["items"]
    moved = transfer(before, current, case["reference"], 1, paired_review.DEFAULT["at"])
    assert (moved["prior_owner"], moved["owner"]) == ("west-review", "east-review")
    assert (moved["reference"], moved["due"]) == (case["reference"], case["due"])
    assert (moved["state"], moved["assignment"]) == ("HOLD", "REVIEW")
    assert (moved["authority"], moved["external_actions"]) == ("none", 0)

    # Both lead IDs have a confirmed link. Count the shared case and exposure once.
    for queue in (before, current):
        result = combined(queue, ["L4", "L5"])
        assert result["state"] == "HOLD"
        facts = result["facts"]
        assert facts["linked_arrivals"] == 2 and facts["unmatched_arrivals"] == 0
        assert facts["distinct_linked_cases"] == facts["linked_cases_staffed"] == 1
        assert facts["linked_exposure_minor"] == {case["currency"]: case["exposure_minor"]}
    repeated = combined(current, ["L4", "L4"])
    assert (repeated["state"], repeated["reason"]) == ("UNVERIFIED", "LINK_MISMATCH")
    print("PASS Juniper: two arrivals, one reassigned review, repeated link rejected, zero external actions")


if __name__ == "__main__":
    main()
