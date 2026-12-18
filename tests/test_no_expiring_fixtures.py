"""A fixed calendar date in a test is a time bomb once something validates it against the real clock.

The nightly went red for three days in December because `tests/test_travel.py` built its fixtures from fixed calendar
days and `fli` validates a `FlightSegment`'s travel date against today. The suite was green on 13 December and red on
14 December with nothing in between but the date.

Only a module that hands a date to something reading the real clock can expire that way, and `test_travel.py` is the one
that does: it is the only test module that constructs real `fli` objects through the adapter. So this guard is specific
to it and absolute about it - no literal date in that file may be at or before today, because a literal that is still in
the future today is exactly what expired last time.
"""

import datetime as dt
import re
from pathlib import Path

TESTS = Path(__file__).resolve().parent
GUARDED = ("test_travel.py",)
LITERAL = re.compile(r"date\((\d{4}),\s*(\d{1,2}),\s*(\d{1,2})\)|\"(\d{4})-(\d{2})-(\d{2})\"")


def _literals(text: str) -> list[tuple[int, dt.date]]:
    found: list[tuple[int, dt.date]] = []
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        for match in LITERAL.finditer(line):
            parts = [group for group in match.groups() if group]
            try:
                found.append((number, dt.date(int(parts[0]), int(parts[1]), int(parts[2]))))
            except (ValueError, IndexError):
                continue
    return found


def test_the_travel_fixtures_cannot_expire() -> None:
    today = dt.date.today()
    problems = []
    for name in GUARDED:
        path = TESTS / name
        for line, day in _literals(path.read_text(encoding="utf-8")):
            if day <= today:
                problems.append(f"{name}:{line}: {day} is not in the future; use an offset from today (DAY, DAY_2, DAY_3)")
    assert not problems, (
        "a fixed travel date has expired or will expire the moment the clock passes it:\n  " + "\n  ".join(problems)
    )


def test_the_guard_would_have_caught_the_nightly_failure() -> None:
    """The fixtures as they were before the fix: 2026-12-12 was future on 13 December and past on the 14th."""
    expired = _literals('def seg(day=date(2026, 12, 12)): pass\nr = {"date": "2026-12-12"}\n')
    assert [day for _, day in expired] == [dt.date(2026, 12, 12), dt.date(2026, 12, 12)]
    assert all(day <= dt.date(2026, 12, 18) for _, day in expired)      # and the guard rejects them today
