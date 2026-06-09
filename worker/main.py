"""
RunPod LiveKit worker entrypoint.

  python -m worker.main          # production (LiveKit Cloud)
  python -m worker.main dev      # local dev mode
"""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> None:
    from pathlib import Path

    from worker.settings import enforce_worker_runtime_policy, setup_logging, setup_paths

    root = setup_paths()
    enforce_worker_runtime_policy()
    setup_logging(root)

    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        print("Usage: python -m worker.main [dev|start]")
        return

    # Default to production worker mode when no LiveKit CLI subcommand is given.
    if len(sys.argv) < 2:
        sys.argv.append("start")

    from worker.pipeline import run_worker

    run_worker()


if __name__ == "__main__":
    main()
