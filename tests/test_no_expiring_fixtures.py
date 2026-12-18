"""A travel fixture that can expire must fail the suite, not the nightly.

The nightly went red for three days in December because `tests/test_travel.py` built its fixtures from fixed calendar
days and `fli` validates a `FlightSegment`'s travel date against the real clock. The suite was green on 13 December and
red on the 14th with nothing in between but the date, and nothing in the repository would have said so first.

The guard checks the fixtures themselves rather than the file's text: the dates `seg()` and `legs3()` build are what
reach the adapter, so those are what has to stay in the future. Literal dates elsewhere in the module (an API payload
that never leaves the fake provider, an intentionally past date in a rejection test) are not this bug and are not
flagged.
"""

import datetime as dt

from tests.test_travel import DAY, DAY_2, DAY_3, legs3, seg


def test_the_travel_fixtures_cannot_expire() -> None:
    today = dt.date.today()
    expired = [day for day in (DAY, DAY_2, DAY_3) if day <= today]
    assert not expired, f"the travel fixtures have expired: {expired}; use an offset from today"
    assert seg().departs.date() > today, "seg() builds a past departure, which fli refuses"
    assert all(leg[2] > today for leg in legs3()), "legs3() builds a past leg, which fli refuses"
