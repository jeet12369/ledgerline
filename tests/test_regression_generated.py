import calendar
import pytest
from datetime import date

from src.ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_non_leap_year():
    """February 2021 (non‑leap) should end on the 28th and not overlap March."""
    feb = month_period(2021, 2)
    assert feb.start == date(2021, 2, 1)
    assert feb.end == date(2021, 2, 28)
    # March period should start on the 1st and its start must be after February's end
    mar = month_period(2021, 3)
    assert mar.start == date(2021, 3, 1)
    assert feb.end < mar.start


def test_february_leap_year():
    """February 2020 (leap) should end on the 29th and not overlap March."""
    feb = month_period(2020, 2)
    assert feb.start == date(2020, 2, 1)
    assert feb.end == date(2020, 2, 29)
    mar = month_period(2020, 3)
    assert mar.start == date(2020, 3, 1)
    assert feb.end < mar.start


@pytest.mark.parametrize("invalid_month", [0, 13, -5, 100])
def test_month_period_invalid_month_raises(invalid_month):
    with pytest.raises(PeriodError):
        month_period(2021, invalid_month)


def test_previous_month_across_year_boundary():
    """When today is in January, previous_month should return December of the prior year."""
    today = date(2022, 1, 5)
    prev = previous_month(today)
    assert prev.start == date(2021, 12, 1)
    assert prev.end == date(2021, 12, 31)


def test_previous_month_regular_case():
    """When today is in March, previous_month should return February of the same year."""
    today = date(2021, 3, 15)
    prev = previous_month(today)
    assert prev.start == date(2021, 2, 1)
    assert prev.end == date(2021, 2, 28)


def test_month_period_days_match_calendar():
    """Invariant: the number of days reported by Period.days() equals the month length."""
    for y, m in (
        (2021, 1),
        (2021, 2),
        (2020, 2),  # leap year
        (2021, 4),
        (1999, 12),
        (2000, 2),  # leap year divisible by 400
    ):
        period = month_period(y, m)
        expected_days = calendar.monthrange(y, m)[1]
        assert period.days() == expected_days
        # also check that the period is immutable and consistent across calls
        same = month_period(y, m)
        assert same == period
        assert same.start == period.start
        assert same.end == period.end
