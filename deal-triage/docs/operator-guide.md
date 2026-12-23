# Review a held assignment

Open [Queue.html](../Queue.html) from a local copy. Start with the [redacted example](../examples/branch-queue.json). One exception has a USD 46,500.01 exposure and a 15:00 UTC deadline. Its two branch references disagree. The exposure is the value under review. It does not estimate a loss.

## Take over a shift

1. Ask the authorized CRM Reconcile operator for a fresh `branch-queue/1` export. Keep the private comparison, native IDs and steward database in their original location. Treat even opaque references and amounts as sensitive.
2. Load the local JSON file in the screen. Use an export of at most 8 MiB. Check the operator, snapshot, review clock and original due time. If another operator owns the work, request a newly authorized export.
3. Choose **Review correction** and inspect the proposed arguments. Ask the source owner to verify which branch is correct. The browser produces a draft. It cannot update CRM or establish the operator's authority.
4. Return the reference, view and decision to the steward's CRM Reconcile desk. Recheck authority there, assign a stable event ID and read back the receipt. Keep the original due time. Discard the draft after any evidence, grant or view change.
5. Reload a fresh queue. If a reply was lost, recover that event with its original body before considering a new decision. Keep a refusal distinct from a correction or restoration.

## Plan capacity without a browser

```sh
python -I -B -S review.py --queue examples/branch-queue.json --slots 1 --at 2026-12-01T15:01:00Z
```

An overdue held item still exits 3 with one available reviewer. A slot means someone can look at the item. Run with zero slots to see the uncovered work. Supply UTC seconds at or after the export clock. Order work by the original deadline. Amounts can break ties within a currency only. There is no foreign-exchange assumption.

Reject an invalid file and reacquire it from the comparison owner. Never edit branch values or clocks in the export. The imported queue uses the original CRM comparison.
