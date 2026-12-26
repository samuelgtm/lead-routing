# Reproduce a discrepancy

Start with a working example on an unmodified copy. Run `python -I -B -S try_case.py` and preserve its exit code. The [replay notes](docs/replay.md) distinguish individual decisions from the complete rehearsal.

## Try one change

Move the last file retrieval to 7,900 ms without changing observation time. The usable window shrinks by 700 ms. Deleting the duplicate CRM retrieval alone changes the duplicate count and leaves usable time intact.

## What makes a useful report

- Record the version and runtime, the command, and one fictional input that isolates the problem.
- State the decision you expected and the governing rule. Describe the actual result, which field differs and who would act on it.
- Include the smallest proposed correction and an example that should stay unchanged. Preserve the existing terms.

[Safe use](SECURITY.md) · [Overview](README.md)

## Report a result you cannot explain

Include the release tag or source revision, runtime version, command with placeholder paths, expected state, actual exit code and a minimal fictional reproduction. Describe the decision that would change. Never attach customer exports, private identifiers, actual messages, access details or screenshots of live records. Follow [the security guide](SECURITY.md) for sensitive reports.
