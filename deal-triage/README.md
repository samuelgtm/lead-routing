# Deal Triage

[Lead Routing](../README.md) · [Operator guide](docs/operator-guide.md) · [Queue contract](docs/bring-your-data.md) · [Agent starter](docs/starter.md)

Schedule disputed deals against staffed slots without resetting response deadlines. Use the [offline queue desk](Queue.html) from a full Lead Routing checkout to draft a decision for the steward.

From the Lead Routing root, run `python -I -B -S agent.py deal-triage example` for the existing queue or `python -I -B -S agent.py combined example` to connect arrival evidence.

## Run the original commands

From this directory with Python 3.12 or newer, run the following for a case that is overdue by one minute.

```sh
python -I -B -S review.py --queue examples/branch-queue.json --slots 1 --at 2026-12-01T15:01:00Z
```

## Hand a case to a different reviewer

Ask the steward for two authorized queue exports for the same snapshot, one from each assignment. Keep the full receiving queue so the case competes for the actual available slots. Run [the transfer check](transfer.py) with the deal reference from CRM Diff, the review clock and a new output path in your private folder.

~~~sh
python -I -B -S transfer.py --previous PRIVATE/first.json --current PRIVATE/current.json --ref REF --at 2026-12-01T14:59:00Z --slots 1 --out PRIVATE/transfer.json
~~~

Use the actual review clock and capacity. The check requires an increased grant revision, a different reviewer, the same evidence and the original due time. Exit 3 keeps the case open. WAITING means there is no review slot yet. REVIEW means a reviewer can investigate the case. Neither state grants permission to change the deal.

[Get the source queues](https://github.com/samuelgtm/crm-diff/blob/main/docs/private-import.md#transfer-a-disputed-deal) · [Check the downstream approvals](https://github.com/MotiveGraph/approval-graph#check-a-transferred-case)

[Original repository and release history](https://github.com/samuelgtm/deal-triage). This edition includes the [MIT license](LICENSE). See the [scope and exclusions](../NOTICE.md).
