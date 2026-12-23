"""Compatibility entry point for the original module commands."""
from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    sys.argv.insert(1, root.name)
    runpy.run_path(str(root.parent / "agent.py"), run_name="__main__")
