# Who owns an overdue exception when review capacity runs out?

**Staff the review and retain the hold.** One slot covers one overdue case. The $46,500.01 remains on hold. Assignment changes who should investigate, never the amount or the due date.

## Run the first decision

From the module folder, run these commands one at a time with the [documented runtime](../README.md). They create a new folder of fictional data next to the checkout. Use an empty destination. Leave the first folder unchanged for comparison.

```sh
python -I -B -S handoff.py --init ../../assignment-review-input
python -I -B -S handoff.py --folder ../../assignment-review-input --at 2026-12-01T15:01:00Z --slots 1
```

Expect **`HOLD` (exit 3)**. Check the [first decision](example-decision.json) before interpreting a nonzero exit. The program cannot authorize an operational change.

## Change one thing

Create a second copy of the practice data.

```sh
python -I -B -S handoff.py --init ../../assignment-review-second
```

Run the folder command with `--slots 0` in place of `--slots 1`. Use exactly the same cutoff.

```sh
python -I -B -S handoff.py --folder ../../assignment-review-second --at 2026-12-01T15:01:00Z --slots 0
```

Expect **`HOLD` (exit 3)**. One overdue case has no reviewer. A second run must preserve the original deadline. Escalate that gap even when the held total is unchanged. Compare the [second decision](changed-decision.json) with the first. An invalid or unverified input supplies no decision amounts.

## Take it to the owner

**Territory operations** · Pass a private reference, first due time, reviewer, site and current hold to territory operations. Require an explicit acceptance or an escalation before the shift ends.

Keep this note in the approved internal system. Use a reference to restricted evidence instead of copying rows into the note.

| Record | What the next person needs |
| --- | --- |
| Decision | The request, scope and action still blocked |
| Evidence | Source revision, cutoff with timezone and private reference |
| Accountability | Responsible owner, original deadline and next review time |
| Resolution | Decision, approving person, time and a way to check the result |

## Check the next cycle

Track overdue cases without a reviewer at each staffing cutoff, then count held cases released without a decision. A smaller visible queue can hide both problems.

[Map your data](bring-your-data.md) · [Operating limits](operator-guide.md) · [Return to Deal Triage](../README.md)
