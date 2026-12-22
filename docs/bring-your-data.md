# Bring your own data

[Overview](../README.md) · [Operator guide](operator-guide.md) · [Workflow contract](../workflow.json) · [Decision schema](decision.schema.json)

**Routing operations** · Measure how many arrivals fell inside a territory gap or conflict.

[Map the files](#input-map) · [Read the decision](#what-to-take-to-the-meeting) · [Run the supplied case](#reproduce-the-supplied-decision)

## Set up a separate folder

Use Python 3.12 from the root of a complete copy. The commands use the standard library. No service or package installation is required.

Run both lines once unchanged to practice. The first creates a new sibling folder containing fictional inputs. The second reads that folder and returns the same decision in supplied mode. A copied example is still fictional.

~~~sh
python -I -B -S handoff.py --init ../enrichment-freshness-input
python -I -B -S handoff.py --folder ../enrichment-freshness-input
~~~

Work in an approved private location. Keep originals read-only. Collect one complete, authorized cut and replace the examples together. Use opaque IDs wherever the contract permits. Keep credentials and unrelated records out.

## Input map

| File relative to the new folder | Example in this project |
| --- | --- |
| `territory.json` | [examples/territory.json](../examples/territory.json) |
| `arrivals.csv` | [examples/arrivals.csv](../examples/arrivals.csv) |

Supply a UTF-8 arrivals.csv with lead_ref and received_ms. Use a separate opaque reference for each arrival. Both files must describe the same field and population on the same clock. The interval includes its start and excludes its end. A lead arriving exactly when a source expires uses the new state. Basis points are truncated to whole units.

**Change one thing in a practice copy.** Move the arrival at 4,000 ms back to 3,999 ms in the practice CSV. Usable arrivals rise from five to six. Clock coverage stays at 76.25%.

[See the changed decision](changed-decision.json) · Expected state `HOLD`.

## What to take to the meeting

**Routing operations** — Compare `usable_time_bps` with `usable_arrival_bps`. Divide each by 100 for a percentage. Use `arrivals_by_state` to separate missing evidence from contradicting sources.

Count arrivals during uncovered periods. Reconcile those arrivals with the fallback queue.

| What the command checks | What the owner still needs to establish |
| --- | --- |
| Source revisions and evidence expiry | Completeness of arrival exports |
| Contiguous outage duration | Independence of the upstream feeds |
| One arrival per reference in the same window | Causal impact on conversion |

Read the two columns independently. They list the scope of the review and the questions outside it.

## Save the decision privately

Append `--save` and a new path outside the project to an example or folder run. For a separate receipt from the practice folder, run the line below.

~~~sh
python -I -B -S handoff.py --folder ../enrichment-freshness-input --save ../enrichment-freshness-decision.json
~~~

The result contains a state, an owner, the scope of the check and the next action. Completed checks also include facts and a fingerprint of the input bytes, controls, workflow and edition. A match supports repeatability. It cannot authenticate the person or system that supplied the files.

| Exit | Meaning | Owner action |
| --- | --- |
| 0 | REVIEW or successful setup | Read the evidence before approving any change. |
| 3 | HOLD | Keep the restriction in force. Follow the next action. |
| 4 | UNVERIFIED | Reacquire missing, changed or out-of-scope evidence. |
| 2 | INVALID or command error | Check the parameters, formats and output path. Ignore any incomplete output. |

Check for duplicate arrival references, clock units, incomplete windows and contradictory source revisions.

A completed replay and a decision answer different questions. The replay can pass while the decision is HOLD. Missing evidence can also cause a parser to reject a file. Treat every nonzero status as a stop.

## Reproduce the supplied decision

~~~sh
python -I -B -S handoff.py --describe
python -I -B -S handoff.py --example
~~~

**HOLD** · Only 5 of 10 leads arrive with usable territory data, despite 76.25% usable time.

The two percentages use different denominators. The clock spans 8,000 ms. Five arrivals fall outside an eligible span, two in conflict and one each in insufficient, stale or withdrawn periods. A basis point is 0.01%.

[Inspect the fictional decision](example-decision.json). Send the affected arrivals to the fallback queue and verify the original event clocks.

## Local operating limits

- Only the named files are read from the input folder. Extra files are ignored. Use regular local files, up to 8 MiB each and 32 MiB combined. Individual engines can impose tighter limits.
- Review runs use a temporary local copy and reread the named inputs before returning facts. Use an approved temporary directory. An interrupted run can leave temporary files.
- Keep amounts in the reported currency and unit. Never add overlapping exposure across reports. A missing value is unknown.
- Keep the receipt private. It can expose commercial values even without raw rows. Recheck source freshness, permissions and earlier decisions before taking action. No command here sends, writes back to a provider or grants approval.

[Privacy and reporting](../SECURITY.md) · [Type and illustration notices](design/README.md)
