"""Verify a change of reviewer from two approved CRM queues without restarting the clock."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assignment_review.queue import number_error, unique
from assignment_review.queue_view import clock, need, schedule


def transfer(before, current, ref, slots, at):
    schedule(before, 0)
    schedule_at = schedule(current, slots, at=at)
    need(before["snapshot"] == current["snapshot"] and before["operator"] != current["operator"]
         and type(before["grant_revision"]) is type(current["grant_revision"]) is int
         and 0 < before["grant_revision"] < current["grant_revision"]
         and clock(before["as_of"]) <= clock(current["as_of"]))
    old, = [x for x in before["items"] if x["reference"] == ref]
    new, = [x for x in current["items"] if x["reference"] == ref]
    due = old["due"]
    need(old["state"] == new["state"] == "HOLD" and old["view"] != new["view"])
    need(all(old[k] == new[k] for k in ("currency", "exposure_minor", "expected", "observed",
                                        "due", "reason", "evidence")))
    review, = [x for x in schedule_at["worklist"] if x["reference"] == ref]
    return dict(schema="review-transfer/1", snapshot=current["snapshot"], reference=ref,
                prior_owner=before["operator"], owner=current["operator"], revision=current["grant_revision"],
                due=due, at=at, seconds_remaining=int((clock(due) - clock(at)).total_seconds()),
                view=new["view"], assignment=review["assignment"], overdue=review["overdue"],
                state="HOLD", authority="none", external_actions=0)


def queue(path):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size <= 8 * 1024**2)
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique, parse_constant=number_error)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "current", "out"):
        cli.add_argument("--" + name, type=Path, required=True)
    cli.add_argument("--ref", required=True)
    cli.add_argument("--slots", type=int, required=True)
    cli.add_argument("--at", required=True)
    args = cli.parse_args()
    try:
        packet = transfer(queue(args.previous), queue(args.current), args.ref, args.slots, args.at)
        target = args.out.absolute()
        need(target == target.resolve() and not target.is_relative_to(Path(__file__).resolve().parent))
        with target.open("x", encoding="utf-8") as f:
            json.dump(packet, f, indent=2)
            f.write("\n")
        print("HOLD", packet["assignment"], "original deadline", packet["due"],
              abs(packet["seconds_remaining"]), "seconds late" if packet["overdue"] else "seconds remaining")
        return 3
    except (OSError, KeyError, TypeError, ValueError, OverflowError, RecursionError):
        print("INVALID  Check the snapshot, deal, grant revision, owner, evidence, deadline and new output path.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
