# Connect fallback arrivals to the review queue

An inbound lead can arrive with stale territory evidence. That tells the routing team to use a fallback. Identifying the disputed deal and assigning a reviewer each require additional evidence.

## Run it

Use Python 3.12 or newer from the Lead Routing root. Use a private folder outside the checkout.

```sh
python -I -B -S agent.py combined example
python -I -B -S agent.py combined init ../shift
python -I -B -S agent.py combined run ../shift --at 2026-12-01T15:01:00Z --slots 1 --save ../shift-review.json
```

The fictional review returns `HOLD` and exits 3. Five arrivals need a fallback. L4 links to a staffed deal on hold. Four arrivals still need a match. Repeat with zero slots and a new output filename. The same overdue deal now waits for a reviewer. Its original deadline and $46,500.01 exposure stay in place.

## Replace the four files together

| File | Required evidence |
| --- | --- |
| [territory.json](../examples/territory.json) | Source revisions, quorum, expiry and observation window for the same territory field. |
| [arrivals.csv](../templates/arrivals.csv) | Opaque lead references and arrival times on the event clock, in milliseconds. |
| [branch-queue.json](../deal-triage/examples/branch-queue.json) | Complete reviewer queue exported under the current assignment. Keep the full competing workload and UTC deadlines. |
| [review-links.csv](../templates/review-links.csv) | Steward-confirmed links from fallback leads to held case references in this exact queue snapshot. [Example](../examples/review-links.csv). |

Give `--at` the UTC review time and `--slots` the staffed capacity, from 0 through 2500. For nonstandard arrival headers, use [an approved layout](agent-run.md#reuse-an-export-layout) and add `--map ../layout.json`. Keep identifiers and receipts private.

## Interpret the worklist

- A lead can link to one case. Multiple arrivals can share a case. The review counts money once per linked case in its own currency.
- Every held case competes for slots. A linked case can wait behind an earlier deadline on an unrelated case.
- Leave the header alone when no matches are confirmed. Unmatched arrivals stay visible. Never create an assignment by guessing from a domain or postal code.
- The queue snapshot ties the links to the supplied queue. It cannot prove the steward’s assertion or the completeness of an upstream export.

Exit 0 means human review. Exit 2 indicates an input problem. Exit 3 preserves holds. Exit 4 requires a new evidence check, such as a stale snapshot, a repeated lead or an unrecognized case. No record changes or notifications are made.

## Existing users

Use `python -I -B -S agent.py example` for coverage alone or `python -I -B -S agent.py deal-triage example` for the independent queue. For the original commands change into [deal-triage](../deal-triage/README.md) inside the full checkout. [Reviewer transfers](../deal-triage/README.md#hand-a-case-to-a-different-reviewer) and [original releases](https://github.com/samuelgtm/deal-triage/releases) remain available.
