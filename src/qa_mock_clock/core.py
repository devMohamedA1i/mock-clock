"""Deterministic mock clock with timers and async sleep (no real waiting)."""

from __future__ import annotations

import asyncio
import heapq
import itertools


class MockClock:
    def __init__(self, start=0.0):
        self._now = float(start)
        self._timers = []
        self._counter = itertools.count()
        self._sleepers = []

    def now(self):
        return self._now

    def call_later(self, delay_seconds, callback):
        handle = {
            "deadline": self._now + float(delay_seconds),
            "seq": next(self._counter),
            "callback": callback,
            "cancelled": False,
        }
        heapq.heappush(self._timers, (handle["deadline"], handle["seq"], handle))
        return handle

    def cancel(self, handle):
        handle["cancelled"] = True

    def advance(self, delta_seconds):
        target = self._now + float(delta_seconds)
        fired = 0
        while self._timers and self._timers[0][0] <= target:
            deadline, _seq, handle = heapq.heappop(self._timers)
            if handle["cancelled"]:
                continue
            self._now = deadline
            handle["callback"]()
            fired += 1
        self._now = target
        still_waiting = []
        for deadline, future in self._sleepers:
            if deadline <= target and not future.done():
                future.set_result(None)
                fired += 1
            elif not future.done():
                still_waiting.append((deadline, future))
        self._sleepers = still_waiting
        return fired

    async def sleep(self, seconds):
        deadline = self._now + float(seconds)
        if deadline <= self._now:
            return None
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        self._sleepers.append((deadline, future))
        await future
        return None

    def pending_timers(self):
        return sum(1 for _d, _s, h in self._timers if not h["cancelled"])

    def reset(self, start=0.0):
        self._now = float(start)
        self._timers.clear()
        self._sleepers.clear()


class TimerQueue:
    """TTL/retry helper built on MockClock callbacks."""

    def __init__(self, clock):
        self.clock = clock
        self.entries = {}

    def set_ttl(self, key, value, ttl_seconds, on_expire=None):
        self.cancel(key)
        handle = self.clock.call_later(
            ttl_seconds,
            lambda: (self.entries.pop(key, None), on_expire() if on_expire else None)[0],
        )
        self.entries[key] = {
            "value": value,
            "handle": handle,
            "expires_at": self.clock.now() + float(ttl_seconds),
        }

    def get(self, key):
        entry = self.entries.get(key)
        if entry is None:
            return None
        if self.clock.now() >= entry["expires_at"]:
            self.entries.pop(key, None)
            return None
        return entry["value"]

    def cancel(self, key):
        entry = self.entries.pop(key, None)
        if entry:
            self.clock.cancel(entry["handle"])
            return True
        return False
