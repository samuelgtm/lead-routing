<h1><picture>
  <source media="(max-width: 600px)" srcset="docs/cover-small.svg">
  <img src="docs/cover.svg" width="1200" alt="Lead Routing · Check territory evidence when each inbound lead arrives.">
</picture></h1>

**Find leads that arrived without a usable territory and check who can review them.** Lead Routing replays each arrival. Its Deal Triage module matches confirmed exceptions to the staffed queue without resetting deadlines.

```sh
python -I -B -S agent.py combined example
```

Five of ten example arrivals need a fallback. One links to a staffed case. **Four still need a match.** The linked deal stays on hold even after a reviewer takes it.

**Try with a coding agent**

> Replay the example at each arrival time. Separate coverage gaps, cases waiting for staff and cases already under review. Preserve the original deadlines and leave ownership unchanged.

Only have a lead CSV? [Prepare a standup queue](https://github.com/ai-gtm-co/revenue-skills/blob/main/docs/standup.md) first. Bring territory history and arrival evidence for the routing replay.

[**Run with your exports**](docs/combined.md) · [Deal Triage](deal-triage/README.md) · [CSV templates](docs/export-fields.md) · [Agent starter](docs/starter.md)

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

## Route leads during a coverage gap

**Bring these records.** A lead arrival log in milliseconds and the effective territory revisions on the same clock. [Field map](docs/bring-your-data.md#input-map) · [Next review](https://github.com/MotiveGraph/approval-graph)

From this checkout, use Python 3.12. Create `../packets` once in a private folder outside Git. The first command creates a fictional packet. [Preflight](docs/agent-run.md#check-the-packet-before-review) checks the inputs. The last command checks that the same files reached the decision.

~~~sh
python -I -B -S agent.py init ../packets/lead-routing
python -I -B -S agent.py preflight ../packets/lead-routing --save ../lead-routing-ready.json
python -I -B -S agent.py run ../packets/lead-routing --expect ../lead-routing-ready.json --save ../lead-routing-decision.json
~~~

**Expected result · `HOLD`.** Five of ten arrivals need a fallback. Check conflict and expiry before assigning an owner. A business hold exits with code 3.

For a real review, build a separate packet from one authorized export set. Replace every sample file together and use fresh output names. The required paths inside `lead-routing/` are `arrivals.csv`, `territory.json`.

<details>
<summary>Open this review in Revenue desk</summary>

Use the matching [Revenue Skills installation](https://github.com/ai-gtm-co/revenue-skills/blob/main/docs/team.md) alongside this checkout. Start here, then switch into the sibling directory.

~~~sh
cd ../revenue-skills
python -I -B -S gtm.py workspace ../packets --out ../lead-routing-cut
python -I -B -S gtm.py run-all ../lead-routing-cut --exports ../packets --only lead-routing --out ../lead-routing-checks
python -I -B -S gtm.py dashboard ../lead-routing-cut --run ../lead-routing-checks --out ../lead-routing-desk.html
~~~

Open the local HTML file and select **Reviews** for the finding, next step and reviewer. Keep `lead-routing-checks/run.json` with the source cut. The [complete inbound review](https://github.com/ai-gtm-co/revenue-skills/blob/main/docs/team.md#inbound) requires the other packets too.

</details>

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

Version 0.4.0. [MIT license](LICENSE) · [Scope and exclusions](NOTICE.md). After extraction, open [Handbook.html](Handbook.html) to search the guides offline. On GitHub the HTML links display source code. [Safe use](SECURITY.md) · [Report a discrepancy](CONTRIBUTING.md)

[Type and illustration notices](docs/design/README.md)

## Carry the original arrival into the response queue

```sh
python -I -B -S arrival_evidence.py --example --origin 2026-11-06T21:49:56Z --save ../arrivals.json
```

The fourth arrival lands exactly at 21:50 UTC when its territory goes stale. The [response clock](https://github.com/ai-gtm-co/revenue-skills/tree/main/skills/gtm-lead-response) can read this file with `--routing` alongside its `--clock` example. It reports a fallback check regardless of the rep's response speed.

For local work replace `--example` with `--folder ../packet` and set the independently verified instant corresponding to `received_ms = 0`. Keep the original IDs, both source files and the resulting receipt private. The command refuses an existing destination. A receipt captures territory state and source hashes. It cannot establish who replied or grant permission to contact a lead.
