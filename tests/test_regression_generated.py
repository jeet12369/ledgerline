import calendar
from datetime import date, datetime, timezone, time, timedelta

import pytest

from ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_month_period_non_leap():
    """February in a non‑leap year should end on the 28th."""
    p = month_period(2021, 2)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28
    # No overlap with March
    march = month_period(2021, 3)
    assert p.end < march.start


def test_february_month_period_leap():
    """February in a leap year should end on the 29th."""
    p = month_period(2020, 2)
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29
    # No overlap with March
    march = month_period(2020, 3)
    assert p.end < march.start


def test_previous_month_boundary():
    """previous_month should return the calendar month preceding the given date."""
    # Typical case
    today = date(2021, 3, 15)
    prev = previous_month(today)
    assert prev.start == date(2021, 2, 1)
    assert prev.end == date(2021, 2, 28)

    # Edge case: today is the first of a month
    today_first = date(2021, 5, 1)
    prev = previous_month(today_first)
    assert prev.start == date(2021, 4, 1)
    assert prev.end == date(2021, 4, 30)


def test_quarter_period_bounds():
    """Quarter periods should span the correct three months."""
    q1 = quarter_period(2021, 1)
    assert q1.start == date(2021, 1, 1)
    assert q1.end == date(2021, 3, 31)
    assert q1.days() == 31 + 28 + 31  # 90 days in 2021 Q1

    q4 = quarter_period(2020, 4)
    assert q4.start == date(2020, 10, 1)
    assert q4.end == date(2020, 12, 31)
    # 31 (Oct) + 30 (Nov) + 31 (Dec) = 92
    assert q4.days() == 92


def test_month_period_invalid_month():
    """Invalid month numbers raise PeriodError."""
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_quarter_period_invalid_quarter():
    """Invalid quarter numbers raise PeriodError."""
    with pytest.raises(PeriodError):
        quarter_period(2021, 0)
    with pytest.raises(PeriodError):
        quarter_period(2021, 5)


def test_period_contains_and_utc_bounds():
    """Period.contains works for both date and datetime, and as_utc_bounds is half‑open."""
    p = month_period(2021, 4)  # April 2021
    # Date inside
    assert p.contains(date(2021, 4, 15))
    # Datetime inside (any time of day)
    dt_inside = datetime(2021, 4, 30, 23, 59, 59, tzinfo=timezone.utc)
    assert p.contains(dt_inside)
    # Outside
    assert not p.contains(date(2021, 5, 1))
    # UTC bounds
    lo, hi = p.as_utc_bounds()
    assert lo == datetime.combine(p.start, time.min, tzinfo=timezone.utc)
    expected_hi = datetime.combine(p.end + timedelta(days=1), time.min, tzinfo=timezone.utc)
    assert hi == expected_hi
    # Half‑open property
    assert lo <= datetime(2021, 4, 15, 12, 0, tzinfo=timezone.utc) < hi
    assert not (lo <= datetime(2021, 5, 1, 0, 0, tzinfo=timezone.utc) < hi)


def test_month_period_days_match_calendar():
    """Invariant: Period.days() equals the calendar month length."""
    for year, month in [(2021, 1), (2021, 2), (2020, 2), (2022, 12), (1999, 7)]:
        p = month_period(year, month)
        expected_days = calendar.monthrange(year, month)[1]
        assert p.days() == expected_days
        assert p.start.day == 1
        assert p.end.day == expected_days
        # Ensure the period length matches the expected number of days
        assert (p.end - p.start).days + 1 == expected_days
