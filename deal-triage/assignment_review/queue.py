"""Plan the capacity to review a redacted queue. No assignment or correction is applied."""
from pathlib import Path
import argparse
import json

from .queue_view import schedule


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Repeated key")
    return dict(pairs)


def number_error(token):
    raise ValueError("Invalid numeric value")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--queue", type=Path, required=True)
    cli.add_argument("--slots", type=int, required=True)
    cli.add_argument("--at", required=True, help="UTC review clock at or after the queue cut")
    args = cli.parse_args()
    try:
        limit = 8 * 1024 * 1024
        with args.queue.open("rb") as f:
            raw = f.read(limit + 1)
        if len(raw) > limit:
            raise ValueError("Size")
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=number_error)
        result = schedule(data, args.slots, at=args.at)
        print(json.dumps(result, indent=2))
        return 3 if result["state"] == "HOLD" else 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        cli.error("Check the queue, UTC clock and slot count. Request a fresh export if needed.")


if __name__ == "__main__":
    raise SystemExit(main())
