"""Billing periods.

Month arithmetic is where subscription billing goes wrong, because months are not a fixed length and
"the same day next month" is undefined for the 29th, 30th and 31st.
"""
from __future__ import annotations

import calendar
from datetime import date


def add_months(start: date, months: int) -> date:
    """The same day-of-month, `months` later, CLAMPED to the last valid day.

    31 January plus one month is 28 February (or the 29th in a leap year), not 3 March. Adding 30 days
    instead drifts the anniversary a little further every cycle, so a subscription started on the 31st
    slowly walks backwards through the month and eventually bills twice in one calendar month.
    """
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(start.day, last))


def period_for(anchor: date, cycles: int = 1) -> tuple:
    """[start, end) for the cycle beginning at `anchor`. Half-open, so consecutive periods neither
    overlap nor leave a gap — the property that stops a day being billed twice or not at all."""
    return anchor, add_months(anchor, cycles)


def days_in_period(start: date, end: date) -> int:
    if end <= start:
        raise ValueError("period end must be after its start")
    return (end - start).days
