# Bring your own data

[Overview](../README.md) · [Operator guide](operator-guide.md) · [Workflow contract](../workflow.json) · [Decision schema](decision.schema.json)

**Territory operations** · Find overdue exceptions that still lack a reviewer and quantify the backlog.

[Map the files](#input-map) · [Read the decision](#what-to-take-to-the-meeting) · [Run the supplied case](#reproduce-the-supplied-decision)

## Set up a separate folder

Use Python 3.12 from the root of a complete copy. The commands use the standard library. No service or package installation is required.

Run both lines once unchanged to practice. The first creates a new sibling folder containing fictional inputs. The second reads that folder and returns the same decision in supplied mode. A copied example is still fictional.

~~~sh
python -I -B -S handoff.py --init ../../assignment-review-input
python -I -B -S handoff.py --folder ../../assignment-review-input --at 2026-12-01T15:01:00Z --slots 1
~~~

Work in an approved private location. Keep originals read-only. Collect one complete, authorized cut and replace the examples together. Use opaque IDs wherever the contract permits. Keep credentials and unrelated records out.

## Input map

| File relative to the new folder | Example in this project |
| --- | --- |
| `branch-queue.json` | [examples/branch-queue.json](../examples/branch-queue.json) |

Use the UTC review clock and slots actually available for this batch. A capacity estimate assumes each batch can reuse all slots. A null estimate with work waiting means there is no capacity.

- `--at` — UTC in YYYY-MM-DDTHH:MM:SSZ at or after the export.
- `--slots` — Available reviewer slots, from 0 to 2500.

Replace every example control when reviewing another period. No control defaults apply to a supplied folder.

**Change one thing in a practice copy.** Set --slots to 0 and retain the same --at value. One overdue review loses its slot. Waiting exposure becomes $46,500.01.

[See the changed decision](changed-decision.json) · Expected state `HOLD`.

## What to take to the meeting

**Territory operations** — Compare `overdue` with `overdue_without_reviewer`. A staffed case can be late. `waiting_minor` is part of the held amount, so adding the two overstates exposure.

Identify the overdue cases without a reviewer. Preserve the original due time when assigning capacity.

| What the command checks | What the owner still needs to establish |
| --- | --- |
| Review clock and deadlines | CRM site proof |
| Available slots | Reviewer identity |
| Unstaffed exposure by currency | Actual reassignment |

Read the two columns independently. They list the scope of the review and the questions outside it.

## Save the decision privately

Append `--save` and a new path outside the project to an example or folder run. For a separate receipt from the practice folder, run the line below.

~~~sh
python -I -B -S handoff.py --folder ../../assignment-review-input --at 2026-12-01T15:01:00Z --slots 1 --save ../../assignment-review-decision.json
~~~

The result contains a state, an owner, the scope of the check and the next action. Completed checks also include facts and a fingerprint of the input bytes, controls, workflow and edition. A match supports repeatability. It cannot authenticate the person or system that supplied the files.

| Exit | Meaning | Owner action |
| --- | --- |
| 0 | REVIEW or successful setup | Read the evidence before approving any change. |
| 3 | HOLD | Keep the restriction in force. Follow the next action. |
| 4 | UNVERIFIED | Reacquire missing, changed or out-of-scope evidence. |
| 2 | INVALID or command error | Check the parameters, formats and output path. Ignore any incomplete output. |

Reacquire a current queue and the original due times. Confirm UTC and available reviewer slots.

A completed replay and a decision answer different questions. The replay can pass while the decision is HOLD. Missing evidence can also cause a parser to reject a file. Treat every nonzero status as a stop.

## Reproduce the supplied decision

~~~sh
python -I -B -S handoff.py --describe
python -I -B -S handoff.py --example
~~~

**HOLD** · One slot covers the overdue case. The $46,500.01 stays on hold.

Allocated means someone can review the case. Compare overdue with overdue_without_reviewer to find the urgent staffing gap. Waiting exposure is a subset of held exposure.

[Inspect the fictional decision](example-decision.json). Confirm the assigned cases with the site steward. Capacity cannot lift a hold.

## Local operating limits

- Only the named files are read from the input folder. Extra files are ignored. Use regular local files, up to 8 MiB each and 32 MiB combined. Individual engines can impose tighter limits.
- Review runs use a temporary local copy and reread the named inputs before returning facts. Use an approved temporary directory. An interrupted run can leave temporary files.
- Keep amounts in the reported currency and unit. Never add overlapping exposure across reports. A missing value is unknown.
- Keep the receipt private. It can expose commercial values even without raw rows. Recheck source freshness, permissions and earlier decisions before taking action. No command here sends, writes back to a provider or grants approval.

[Privacy and reporting](../../SECURITY.md)
