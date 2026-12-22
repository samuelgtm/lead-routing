# Did routing work at the instant the lead arrived?

**Send five arrivals to fallback.** The territory was usable for 6,100 of 8,000 ms. Only five of ten arrivals landed inside a usable interval. The time percentage alone would understate queue demand.

## Run the first decision

From the repository root, run these commands one at a time with the [documented runtime](../README.md). They create a new folder of fictional data next to the checkout. Use an empty destination. Leave the first folder unchanged for comparison.

```sh
python -I -B -S handoff.py --init ../enrichment-freshness-input
python -I -B -S handoff.py --folder ../enrichment-freshness-input
```

Expect **`HOLD` (exit 3)**. Check the [first decision](example-decision.json) before interpreting a nonzero exit. The program cannot authorize an operational change.

## Change one thing

Create a second copy of the practice data.

```sh
python -I -B -S handoff.py --init ../enrichment-freshness-second
```

In `arrivals.csv` change the arrival of L4 from `4000` to `3999`. Keep the event ID, source observations and the other nine arrivals unchanged.

```sh
python -I -B -S handoff.py --folder ../enrichment-freshness-second
```

Expect **`HOLD` (exit 3)**. Six of ten arrivals now have a usable territory. The time score remains 76.25%. The expiry boundary belongs to the new state and tied timestamps still represent different leads. Compare the [second decision](changed-decision.json) with the first. An invalid or unverified input supplies no decision amounts.

## Take it to the owner

**Routing operations** · Preserve the original arrival and response deadline. Route missing, stale, withdrawn or conflicting evidence to the fallback owner. A recovered source cannot retroactively change the first routing decision.

Keep this note in the approved internal system. Use a reference to restricted evidence instead of copying rows into the note.

| Record | What the next person needs |
| --- | --- |
| Decision | The request, scope and action still blocked |
| Evidence | Source revision, cutoff with timezone and private reference |
| Accountability | Responsible owner, original deadline and next review time |
| Resolution | Decision, approving person, time and a way to check the result |

## Check the next cycle

Compare the share of arrivals that needed fallback with the share of elapsed time the territory was unusable. Break out the longest gap and fallback response time by territory.

[Map your data](bring-your-data.md) · [Operating limits](operator-guide.md) · [Return to Enrichment Freshness](../README.md)
