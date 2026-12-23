# Lead Routing export templates

Save the raw CSV files under the paths below in a private packet. In a full checkout they are already in `templates/`. The blank files contain headers only. Keep IDs as text, use UTF-8 and ISO dates, and check units before mapping. Examples are fictional.

[Required control files](bring-your-data.md#input-map) · [Review a column mapping](agent-run.md#reuse-an-export-layout)

Supply these companion files from the same review scope where applicable. `territory.json`

## arrivals.csv

[Download blank CSV](../templates/arrivals.csv) · [See populated example](../examples/arrivals.csv)

| Header | Meaning | Example |
| --- | --- | --- |
| `lead_ref` | Unique arrival reference | `L1` |
| `received_ms` | Integer milliseconds on the territory event clock | `200` |

## Review links for the combined review

[Blank link template](../templates/review-links.csv) · [Fictional example](../examples/review-links.csv) · [Match rules](combined.md)

The optional combined workflow uses `lead_ref` from the arrival export, `reference` from a held queue item and `snapshot` from that queue. Keep each lead on at most one row. Leave the file header alone when there are no verified matches.
