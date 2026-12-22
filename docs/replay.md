# Replay the decision

[Overview](../README.md) · [Operator guide](operator-guide.md) · [Original outputs](results.json)

Run each command from the root. Exit codes belong to the underlying program. The separate rehearsal command compares each output with the original example.

## Observed window

~~~sh
python -I -B -S review.py examples/territory.json --json
~~~

Expected process exit `0`.

From 4,000 to 5,300 ms the cause changes twice. Keep the full 1,300 ms interruption together.

## Remove repeated fetch

~~~sh
python -I -B -S review.py examples/without-retry.json --json
~~~

Expected process exit `0`.

The 3,900 ms retrieval repeats an old observation. Removing it has no effect on usable time.

## Late recovery

~~~sh
python -I -B -S review.py examples/late-recovery.json --json
~~~

Expected process exit `0`.

The last recovery arrives at 7,900 ms. Just 100 ms of the final agreement remains inside the window.

## Before accepting a different result

1. Save the original input and the rule or cutoff in force. Record who supplied each.
2. Change one fact in a separate copy. Write down the result you expect before running it.
3. Compare the complete evidence with a person who owns that decision. Stop on an unexplained difference.

### A useful challenge

Move the last file retrieval to 7,900 ms without changing observation time. The usable window shrinks by 700 ms. Deleting the duplicate CRM retrieval alone changes the duplicate count and leaves usable time intact.

### Boundary

Two feeds copied from the same upstream export do not provide independent confirmation. This measure describes one field over time. It cannot estimate conversion loss or the fraction of actual leads affected.
