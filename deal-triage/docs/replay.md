# Replay the decision

[Overview](../README.md) · [Operator guide](operator-guide.md) · [Original outputs](results.json)

Run each command from the root. Exit codes belong to the underlying program. The separate rehearsal command compares each output with the original example.

## No reviewer

~~~sh
python -I -B -S review.py --queue examples/branch-queue.json --slots 0 --at 2026-12-01T14:59:00Z
~~~

Expected process exit `3`.

At 14:59 the item needs a reviewer. Its original deadline has one minute left.

## Deadline

~~~sh
python -I -B -S review.py --queue examples/branch-queue.json --slots 1 --at 2026-12-01T15:00:00Z
~~~

Expected process exit `3`.

At 15:00 the case fits. Overdue first becomes true after this instant. The branch dispute still holds the deal.

## One minute late

~~~sh
python -I -B -S review.py --queue examples/branch-queue.json --slots 1 --at 2026-12-01T15:01:00Z
~~~

Expected process exit `3`.

At 15:01 the reviewer still has capacity. Preserve the 15:00 deadline and alert the steward.

## Before accepting a different result

1. Save the original input and the rule or cutoff in force. Record who supplied each.
2. Change one fact in a separate copy. Write down the result you expect before running it.
3. Compare the complete evidence with a person who owns that decision. Stop on an unexplained difference.

### A useful challenge

Run the final command with zero slots at the same UTC time. The item should be waiting and overdue. Set the clock back to the instant of the deadline and it should still be waiting, with overdue false.

### Boundary

The queue reader checks shape, owner consistency and time. It cannot authenticate the operator or verify the CRM evidence behind a redacted reference. Use a fresh export from the owner.
