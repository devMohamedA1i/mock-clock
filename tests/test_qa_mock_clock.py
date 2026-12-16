import asyncio
import json

from qa_mock_clock import MockClock, TimerQueue
from qa_mock_clock.cli import main


def test_timers_fire_in_order():
    clock = MockClock()
    fired = []
    clock.call_later(5, lambda: fired.append("c"))
    clock.call_later(1, lambda: fired.append("a"))
    clock.call_later(3, lambda: fired.append("b"))
    assert clock.advance(4) == 2
    assert fired == ["a", "b"]
    assert clock.now() == 4.0
    clock.advance(2)
    assert fired == ["a", "b", "c"]


def test_ttl_expiry():
    clock = MockClock()
    queue = TimerQueue(clock)
    expired = []
    queue.set_ttl("k", "v", 10, on_expire=lambda: expired.append(True))
    assert queue.get("k") == "v"
    clock.advance(11)
    assert queue.get("k") is None
    assert expired == [True]


def test_async_sleep():
    async def scenario():
        clock = MockClock()
        done = []

        async def sleeper():
            await clock.sleep(10)
            done.append(clock.now())

        task = asyncio.create_task(sleeper())
        await asyncio.sleep(0)
        clock.advance(10)
        await task
        return done

    assert asyncio.run(scenario()) == [10.0]


def test_cli(capsys):
    assert main(["--advance", "5", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["now"] == 5.0
    assert payload["fired"] == ["tick", "session"]
