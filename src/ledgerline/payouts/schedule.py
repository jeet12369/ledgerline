"""When a merchant gets paid."""
from __future__ import annotations

from datetime import date, timedelta

WEEKEND = (5, 6)
#: Bank holidays we settle around. Deliberately a small fixed set — a real system reads a calendar
#: service, and the behaviour under test is the shifting, not the completeness of the list.
HOLIDAYS = {date(2026, 1, 1), date(2026, 12, 25), date(2026, 12, 26)}


def is_business_day(day: date) -> bool:
    return day.weekday() not in WEEKEND and day not in HOLIDAYS


def next_business_day(day: date) -> date:
    d = day + timedelta(days=1)
    while not is_business_day(d):
        d += timedelta(days=1)
    return d


def payout_date(captured_on: date, hold_days: int = 2) -> date:
    """The date funds land, counting BUSINESS days from capture.

    Counting calendar days instead is the "you said 2 days and it took 4" complaint, and it is worse at
    a weekend boundary: a Friday capture with a 2-day hold lands Tuesday, not Sunday.
    """
    if hold_days < 0:
        raise ValueError("hold_days cannot be negative")
    d = captured_on
    remaining = hold_days
    while remaining > 0:
        d = next_business_day(d)
        remaining -= 1
    return d if is_business_day(d) else next_business_day(d)
