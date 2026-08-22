import calendar
import pytest
from datetime import date, datetime, timezone, time, timedelta

from src.ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_non_leap_month_period_bounds():
    # February 2021 is not a leap year, should have 28 days
    p = month_period(2021, 2)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28

    lo, hi = p.as_utc_bounds()
    # lower bound is start at midnight UTC
    assert lo == datetime(2021, 2, 1, 0, 0, tzinfo=timezone.utc)
    # upper bound is the first instant of the next day after the period (i.e., March 1)
    assert hi == datetime(2021, 3, 1, 0, 0, tzinfo=timezone.utc)


def test_february_leap_year_month_period_bounds():
    # February 2020 is a leap year, should have 29 days
    p = month_period(2020, 2)
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29

    lo, hi = p.as_utc_bounds()
    assert lo == datetime(2020, 2, 1, 0, 0, tzinfo=timezone.utc)
    # Upper bound must be March 1, not February 30 (which doesn't exist)
    assert hi == datetime(2020, 3, 1, 0, 0, tzinfo=timezone.utc)


def test_previous_month_cross_year_boundary():
    # For a date in January, previous_month should return December of the prior year
    today = date(2021, 1, 5)
    p = previous_month(today)
    assert p.start == date(2020, 12, 1)
    assert p.end == date(2020, 12, 31)
    assert p.days() == 31

    # For a date in March, previous_month should return February (non‑leap year)
    today = date(2021, 3, 15)
    p = previous_month(today)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28


def test_month_period_invalid_month_raises():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_quarter_period_covers_three_months():
    # Q1 of 2021 should start Jan 1 and end Mar 31
    p = quarter_period(2021, 1)
    assert p.start == date(2021, 1, 1)
    assert p.end == date(2021, 3, 31)
    # Days should equal sum of days in Jan, Feb, Mar (non‑leap year)
    expected_days = (
        calendar.monthrange(2021, 1)[1]
        + calendar.monthrange(2021, 2)[1]
        + calendar.monthrange(2021, 3)[1]
    )
    assert p.days() == expected_days


def test_month_period_days_invariant():
    # For a variety of months, the Period.days() must match the calendar's month length
    for year, month in (
        (2021, 1),
        (2021, 2),
        (2020, 2),  # leap year
        (2021, 4),
        (1999, 12),
    ):
        p = month_period(year, month)
        assert p.days() == calendar.monthrange(year, month)[1]
