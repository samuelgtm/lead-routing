<h1><picture>
  <source media="(max-width: 600px)" srcset="docs/cover-small.svg">
  <img src="docs/cover.svg" width="1200" alt="Lead Routing · Check territory evidence when each inbound lead arrives.">
</picture></h1>

**Measure how many leads your rules could route when they arrived.** A dashboard can show healthy feed uptime while a burst of inbound demand lands inside a stale or disputed territory window.

[Agent starter](docs/starter.md) · [CSV templates](docs/export-fields.md) · [Map exports and run an agent review](docs/agent-run.md) · [Compare runs](docs/agent-run.md#compare-two-reviews)

[**Use your data**](#use-your-own-data) &nbsp; · &nbsp; [Output JSON](docs/example-decision.json) &nbsp; · &nbsp; [Arrival format](examples/arrivals.csv) &nbsp; · &nbsp; [Time-window logic](enrichment_freshness/enrichment.py)

| Exposure at the moment of arrival | What to expect |
| --- | --- |
| **Bring** | Timestamped territory observations, retrieval times and one row per lead arrival on the same clock. |
| **Read** | Usable time, the longest interruption and arrivals affected by conflict, expiry, withdrawal or insufficient evidence. |
| **Routing operations** | Route affected arrivals to a fallback owner with the original response deadline. This tool measures coverage and leaves assignment to your routing system. |

Run `python -I -B -S handoff.py --example --brief` for a short decision with the example files. Add `--brief` to your `--folder` command for the same view of a private export. The saved JSON keeps the exact values for reconciliation.

## When is a territory safe to use?

The fictional territory is usable for 76.25% of the window. Only 5 of 10 leads arrive during those intervals. A repeated fetch at 3,900 ms carries an old observation, so the original territory still expires at 4,000 ms.

<picture>
  <source media="(max-width: 600px)" srcset="docs/decision-small.svg">
  <img src="docs/decision.svg" width="1080" alt="Two feeds agree for 6,100 of 8,000 milliseconds. One outage lasts 1,300 ms. Fictional case.">
</picture>

| Scenario | Result | Interpretation |
| --- | --- | --- |
| Original window | **76.25%** | From 4,000 to 5,300 ms the cause changes twice. Keep the full 1,300 ms interruption together. |
| No duplicate | **76.25%** | The 3,900 ms retrieval repeats an old observation. Removing it has no effect on usable time. |
| Later recovery | **67.50%** | The last recovery arrives at 7,900 ms. Just 100 ms of the final agreement remains inside the window. |

Inspect the [file with the duplicate retrieval removed](examples/without-retry.json). The time in agreement stays the same. Then compare the [later recovery](examples/late-recovery.json).

[Saved outcomes](docs/results.json) &nbsp; · &nbsp; [Territory file](examples/territory.json)

## How many leads need a fallback?

Fictional replay with one change to the input.

| L4 arrival | 4,000 ms | 3,999 ms |
| --- | --- | --- |
| Leads with a usable territory | 5 of 10 | 6 of 10 |
| Fallback queue | 5 leads | 4 leads |
| Review | [HOLD](docs/example-decision.json) | [HOLD](docs/changed-decision.json) |

The territory expires at 4,000 ms. Moving one arrival across that boundary changes the queue even though coverage stays at 76.25% of the window.

[Reproduce the change](docs/bring-your-data.md) · [Copy an agent prompt](docs/starter.md) · [See the inbound route](https://github.com/ai-gtm-co/revenue-skills/blob/main/docs/routes.md#inbound)

## Use your own data

Use Python 3.12 in the project root. Start in a private workspace with a new sibling folder. The first command creates sample files. The second reads that folder locally.

~~~sh
python -I -B -S handoff.py --init ../enrichment-freshness-input
python -I -B -S handoff.py --folder ../enrichment-freshness-input
~~~

Keep the original export read-only. Follow the [input map](docs/bring-your-data.md#input-map) to replace the sample files together for one authorized review. Run only the `--folder` command again. Keep the inputs and results outside Git.

**Read the result.** Compare `usable_time_bps` with `usable_arrival_bps`. Divide each by 100 for a percentage. Use `arrivals_by_state` to separate missing evidence from contradicting sources.

[Operator guide](docs/operator-guide.md) · [Decision schema](docs/decision.schema.json) · [Save the decision privately](docs/bring-your-data.md#save-the-decision-privately)

## Review a folder

The folder command uses fictional inputs for this run. Only 5 of 10 leads arrive with usable territory data, despite 76.25% usable time.

~~~sh
python -I -B -S handoff.py --example
~~~

Expect `HOLD` and exit 3. Send the affected arrivals to the fallback queue and verify the original event clocks.

[Set up your own folder](docs/bring-your-data.md) · [Expected summary](docs/example-decision.json) · [Change one condition](docs/changed-decision.json) · [Command reference](workflow.json)

## Run the example

From the project root, use Python 3.12 to run the fictional case locally.

~~~sh
python -I -B -S try_case.py
python -I -B -S try_case.py --json
~~~

Use `--json` to inspect the evidence. A successful replay can include a held decision. Open [Review.html](Review.html) locally to compare the outcomes.

## How the decision works

Use the source observation to set expiry and retrieval time to set first availability. Sweep every boundary in the reporting window. Merge consecutive unusable spans before measuring the longest interruption, including spans with different causes.

## Change the inputs

Try one change in a separate practice copy. Keep the original as a baseline.

~~~sh
python -I -B -S review.py examples/territory.json --json
~~~

Move the last file retrieval to 7,900 ms without changing observation time. The usable window shrinks by 700 ms. Deleting the duplicate CRM retrieval alone changes the duplicate count and leaves usable time intact.

[Follow the input rules](docs/operator-guide.md) · [See the exact commands and exit codes](docs/replay.md)

## Who decides next

Ask the routing owner to define the required quorum and a fallback before the first replay. Track usable time, longest continuous gap and affected leads separately. The last quantity needs arrival records that are outside this example.

Two feeds copied from the same upstream export do not provide independent confirmation. This measure describes one field over time. It cannot estimate conversion loss or the fraction of actual leads affected.

## In the next review

Compare the share of arrivals that needed fallback with the share of elapsed time the territory was unusable. Break out the longest gap and fallback response time by territory.

[Compare both results and prepare the owner’s decision note](docs/decision-note.md)

For the next step, test the expected owner against capacity and territory rules in [Route Audit](https://github.com/ai-gtm-co/revenue-skills/tree/main/skills/gtm-route-audit). Bring the assignment records separately.

## Scope and feedback

Version 0.3.0. No open-source license is supplied for the original work. After extraction, open [Handbook.html](Handbook.html) to search the guides offline. On GitHub the HTML links display source code. [Safe use](SECURITY.md) · [Report a discrepancy](CONTRIBUTING.md)

[Type and illustration notices](docs/design/README.md)
