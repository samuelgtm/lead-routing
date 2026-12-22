<h1><picture>
  <source media="(max-width: 600px)" srcset="docs/cover-small.svg">
  <img src="docs/cover.svg" width="1200" alt="Enrichment Freshness · Two feeds agree for 6,100 of 8,000 milliseconds. One outage lasts 1,300 ms. Fictional example.">
</picture></h1>

[**Run the example**](#run-the-example) &nbsp; · &nbsp; [Compare two decisions](docs/decision-note.md) &nbsp; · &nbsp; [Use your data](docs/bring-your-data.md) &nbsp; · &nbsp; [Operator guide](docs/operator-guide.md) &nbsp; · &nbsp; [Input](examples/territory.json) &nbsp; · &nbsp; [Saved results](docs/results.json) &nbsp; · &nbsp; [Source](enrichment_freshness/enrichment.py)

**Two feeds agree for 6,100 of 8,000 milliseconds. One outage lasts 1,300 ms.**

A territory arrives from a CRM and a file. The CRM repeats the same observation just before expiry. A dashboard counting successful fetches would mark that as fresh. The field still goes stale at 4,000 ms.

## Run the example

Open a terminal at the root of the extracted folder. Use Python 3.12. The fictional example runs locally without installing packages or connecting an account.

~~~sh
python -I -B -S try_case.py
python -I -B -S try_case.py --json
~~~

The first command checks each saved outcome. The second prints the evidence behind it. Exit 0 from the rehearsal means the outputs match, including any holds. Open [Review.html](Review.html) locally to make your own call and compare the outcomes.

## When is a territory safe to use?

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

## How the decision works

Use the source observation to set expiry and retrieval time to set first availability. Sweep every boundary in the reporting window. Merge consecutive unusable spans before measuring the longest interruption, including spans with different causes.

## Change the inputs

Copy the necessary inputs to a private folder outside the repository. Preserve a baseline and use a separate, authorized source for the facts that govern the decision. Start with the bundled example below.

~~~sh
python -I -B -S review.py examples/territory.json --json
~~~

Move the last file retrieval to 7,900 ms without changing observation time. The usable window shrinks by 700 ms. Deleting the duplicate CRM retrieval alone changes the duplicate count and leaves usable time intact.

[Follow the input rules](docs/operator-guide.md) · [See the exact commands and exit codes](docs/replay.md)

## Who decides next

Ask the routing owner to define the required quorum and a fallback before the first replay. Track usable time, longest continuous gap and affected leads separately. The last quantity needs arrival records that are outside this example.

Two feeds copied from the same upstream export do not provide independent confirmation. This measure describes one field over time. It cannot estimate conversion loss or the fraction of actual leads affected.

## Review a folder

Only 5 of 10 leads arrive with usable territory data, despite 76.25% usable time. This is the fictional input for the folder command.

~~~sh
python -I -B -S handoff.py --example
~~~

Expect `HOLD` and exit 3. Send the affected arrivals to the fallback queue and verify the original event clocks.

[Set up your own folder](docs/bring-your-data.md) · [Expected summary](docs/example-decision.json) · [Change one condition](docs/changed-decision.json) · [Command reference](workflow.json)

## In the next review

Compare the share of arrivals that needed fallback with the share of elapsed time the territory was unusable. Break out the longest gap and fallback response time by territory.

[Compare both results and prepare the owner’s decision note](docs/decision-note.md)

## Scope and feedback

Version 0.3.0. No open-source license is supplied for the original work. After extraction, open [Handbook.html](Handbook.html) to search the guides offline. On GitHub the HTML links display source code. [Safe use](SECURITY.md) · [Report a discrepancy](CONTRIBUTING.md)

[Type and illustration notices](docs/design/README.md)
