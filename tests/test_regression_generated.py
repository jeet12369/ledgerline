import calendar
import pytest
from datetime import date, datetime, timezone, time, timedelta

from ledgerline.reporting.periods import month_period, previous_month, PeriodError


def test_month_period_february_non_leap_year():
    p = month_period(2021, 2)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28
    # UTC bounds should be [2021-02-01 00:00, 2021-03-01 00:00)
    lo, hi = p.as_utc_bounds()
    assert lo == datetime(2021, 2, 1, 0, 0, tzinfo=timezone.utc)
    assert hi == datetime(2021, 3, 1, 0, 0, tzinfo=timezone.utc)


def test_month_period_february_leap_year():
    p = month_period(2020, 2)
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29
    lo, hi = p.as_utc_bounds()
    assert lo == datetime(2020, 2, 1, 0, 0, tzinfo=timezone.utc)
    assert hi == datetime(2020, 3, 1, 0, 0, tzinfo=timezone.utc)


def test_previous_month_on_march_day():
    today = date(2021, 3, 15)
    p = previous_month(today)
    # Should cover February 2021 only
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    # March 1st must not be contained
    assert not p.contains(date(2021, 3, 1))
    # February 28th must be contained
    assert p.contains(date(2021, 2, 28))


def test_month_period_invalid_month_raises():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_month_period_days_match_calendar():
    # Invariant: days() equals the number of days reported by calendar.monthrange
    for y, m in (
        (2021, 1),
        (2021, 2),
        (2020, 2),  # leap year
        (2021, 4),
        (1999, 12),
        (2000, 2),  # leap year divisible by 400
    ):
        p = month_period(y, m)
        expected_days = calendar.monthrange(y, m)[1]
        assert p.days() == expected_days
        # also check that start is the first day and end is the last day
        assert p.start == date(y, m, 1)
        assert p.end == date(y, m, expected_days)
