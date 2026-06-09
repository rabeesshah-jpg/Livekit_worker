"""LiveKit realtime voice pipeline entry."""

from __future__ import annotations


def run_worker() -> None:
    from agent.entrypoint import main

    main()
