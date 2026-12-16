# qa-mock-clock

Injectable deterministic clock and timer controller for testing TTLs, retries, and cron jobs without real waiting. Built with Python for property testing, fuzzing, and load simulation, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Time-based bugs need fake time: advance deterministically, fire timers in order, and wake async sleepers without sleeping.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo timers and TTL expiry:

```bash
qa-mock-clock --advance 5 --json
```

3. Python API:

```bash
python3 -c "from qa_mock_clock import MockClock; c=MockClock(); c.advance(3); print(c.now())"
```

## Architecture

`advance` fires due callbacks in deadline order (setting `now` to each deadline as it fires) and resolves sleepers. `TimerQueue` layers keyed TTL entries with expiry callbacks on top of the same clock.

## Usage

```python
from qa_mock_clock import MockClock

clock = MockClock()
clock.call_later(5, fire)
clock.advance(5)
```

CLI flags: `--advance SECONDS` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
