"""Charging for part of a period."""
from __future__ import annotations

from datetime import date
from decimal import Decimal

from ..core.rounding import to_cents, to_working
from .periods import days_in_period


def prorate(amount: Decimal, start: date, end: date, from_day: date) -> Decimal:
    """The share of `amount` covering [from_day, end) within the period [start, end).

    Prorated against the ACTUAL length of this period, not an assumed 30 days. A February upgrade
    prorated on a 30-day month overcharges by a fifteenth; an assumed 30-day month in a 31-day one
    undercharges. Customers notice the first and finance notices the second.
    """
    if not (start <= from_day <= end):
        raise ValueError("from_day must fall within the period")
    total_days = days_in_period(start, end)
    remaining = (end - from_day).days
    ratio = to_working(Decimal(remaining) / Decimal(total_days))
    return to_cents(Decimal(amount) * ratio)


def credit_unused(amount: Decimal, start: date, end: date, cancelled_on: date) -> Decimal:
    """What to refund when a subscription ends mid-period."""
    return prorate(amount, start, end, cancelled_on)
