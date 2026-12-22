# Measure how long routing could trust a territory

Run `python -I -B -S review.py examples/territory.json`. The [input](../examples/territory.json) asks for two agreeing sources. Each observation lasts 4,000 milliseconds from when it was observed. The desk can use it only after retrieval.

| Interval in ms | Status | Why |
|---|---|---|
| 0–200 | insufficient | The second source has not arrived |
| 200–4,000 | usable | Both sources agree on A |
| 4,000–4,200 | stale | Retrieving the same CRM revision at 3,900 did not refresh it |
| 4,200–4,700 | insufficient | Only the new file observation is current |
| 4,700–5,300 | conflict | CRM says A and the file says B |
| 5,300–6,800 | usable | Both now say B |
| 6,800–7,200 | withdrawn | The file owner withdraws the observation |
| 7,200–8,000 | usable | An independent new revision restores agreement |

Starts are inclusive and ends exclusive. Add 3,800, 1,500 and 800 to get **6,100 usable milliseconds**. From 4,000 to 5,300 the cause changes twice while routing remains interrupted. Counting each cause separately hides the longest 1,300 ms gap.

## Adapt the timeline

Use one entity and field per file. Declare the independent sources, required quorum, observation lifetime and reporting window before looking at the results. Use one consistent millisecond clock. A copied enrichment feed and its upstream CRM may represent the same source.

For each event retain the original source, revision, `observed_ms` and `retrieved_ms`. Use `OBSERVED` with an opaque normalized `value_key` or `WITHDRAWN` with a null value. Keep retrieval history for duplicates. Do not revise the observation time when replaying a cached value. Resolve competing payloads for the same revision at the source.

Read the spans against the actual routing instants. Hold affected decisions during a gap, assign the field owner and require a current confirmed value before resuming. Keep a separate queue for decisions made during a disputed interval. A later agreement cannot establish what was knowable earlier.

The file supports up to 16 sources and 512 events. This is a field quality exercise. It cannot verify provider independence, grant access or demonstrate accurate routing merely from a high availability percentage.
