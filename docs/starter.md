# Lead Routing agent starter

## Combine both checks

> Run `python -I -B -S agent.py combined example` in this checkout. Read stdout even on a hold. Report linked and unmatched fallback arrivals, waiting cases and overdue work separately. Count a linked deal once per currency and retain all holds. Label the case fictional. For private work request the files and controls in [the combined input guide](combined.md). Keep all processing local. Never send or write to a CRM.

## Rehearse with the bundled case

> From the trusted lead-routing checkout, run `python -I -B -S agent.py example`. Read the JSON even on exit 3. Give routing operations a shift handoff. Separate time coverage from arrival coverage, break down fallback demand by cause and identify the event clocks to verify. Label the result fictional. Cite the exact fields or stop reason. Explain which conclusion changes in [the second case](changed-decision.json) and why. Use only local files.

## Review a private export

Replace `<packet>` with an authorized folder outside the checkout. The agent needs Python 3.12 and the runtime in [the contract](../workflow.json). Use an environment approved for the data.

> Work locally in lead-routing. Read `python -I -B -S agent.py describe` and check <packet> against its file list. Ask me for missing controls or review times. Do not infer them from examples. If headers differ, propose a mapping with the map command and wait for my approval before applying it. Run `python -I -B -S agent.py run <packet>` with those controls. Give routing operations a shift handoff. Separate time coverage from arrival coverage, break down fallback demand by cause and identify the event clocks to verify. Return the state, evidence, outstanding risk and the next action for routing operations. Use totals and opaque references only. Carry forward every hold. On invalid or unverified evidence report the blocker and recovery step only. Do not contact anyone, change records or upload data.

## What to check

**How many leads need a fallback?** The territory expires at 4,000 ms. Moving one arrival across that boundary changes the queue even though coverage stays at 76.25% of the window.

[Commands and exit codes](agent-run.md) · [Input requirements](bring-your-data.md) · [Workflow map](https://github.com/ai-gtm-co/revenue-skills/blob/main/docs/routes.md#inbound)
