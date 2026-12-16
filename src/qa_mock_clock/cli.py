"""CLI for qa-mock-clock."""

from __future__ import annotations

import argparse
import asyncio
import json

from . import __version__
from .core import MockClock, TimerQueue


def build_parser():
    p = argparse.ArgumentParser(
        prog="qa-mock-clock", description="Demo deterministic timers and TTLs."
    )
    p.add_argument("--advance", type=float, default=5)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    async def run():
        clock = MockClock()
        queue = TimerQueue(clock)
        fired = []
        queue.set_ttl("session", "abc", ttl_seconds=3, on_expire=lambda: fired.append("session"))
        clock.call_later(1, lambda: fired.append("tick"))
        clock.advance(args.advance)
        return {"now": clock.now(), "fired": fired, "session_get": queue.get("session")}

    result = asyncio.run(run())
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
