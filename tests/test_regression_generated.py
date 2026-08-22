import calendar
import pytest
from datetime import date

from src.ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_non_leap_month_period():
    # February 2021 is not a leap year, should end on the 28th
    feb = month_period(2021, 2)
    assert feb.start == date(2021, 2, 1)
    assert feb.end == date(2021, 2, 28)
    # March 1st must not be contained
    assert not feb.contains(date(2021, 3, 1))
    # The period length should be 28 days
    assert feb.days() == 28


def test_february_leap_month_period():
    # February 2020 is a leap year, should end on the 29th
    feb = month_period(2020, 2)
    assert feb.start == date(2020, 2, 1)
    assert feb.end == date(2020, 2, 29)
    # March 1st must not be contained
    assert not feb.contains(date(2020, 3, 1))
    # The period length should be 29 days
    assert feb.days() == 29


def test_previous_month_across_year_boundary():
    # From March 15, 2021 the previous month should be February 2021
    prev = previous_month(date(2021, 3, 15))
    assert prev.start == date(2021, 2, 1)
    assert prev.end == date(2021, 2, 28)

    # From January 5, 2021 the previous month should be December 2020
    prev = previous_month(date(2021, 1, 5))
    assert prev.start == date(2020, 12, 1)
    assert prev.end == date(2020, 12, 31)


def test_quarter_period_boundaries():
    q1 = quarter_period(2021, 1)
    assert q1.start == date(2021, 1, 1)
    assert q1.end == date(2021, 3, 31)
    assert q1.contains(date(2021, 3, 31))
    assert not q1.contains(date(2021, 4, 1))

    q4 = quarter_period(2020, 4)
    assert q4.start == date(2020, 10, 1)
    assert q4.end == date(2020, 12, 31)


def test_month_period_invalid_month_raises():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_quarter_period_invalid_quarter_raises():
    with pytest.raises(PeriodError):
        quarter_period(2021, 0)
    with pytest.raises(PeriodError):
        quarter_period(2021, 5)


def test_month_period_days_match_calendar():
    # Invariant: the number of days reported by Period.days() must equal the
    # actual number of days in that month according to calendar.monthrange.
    for yr, mo in (
        (2021, 1),
        (2021, 2),
        (2020, 2),  # leap year
        (2021, 4),
        (1999, 12),
        (2000, 2),  # leap year divisible by 400
    ):
        period = month_period(yr, mo)
        expected_days = calendar.monthrange(yr, mo)[1]
        assert period.days() == expected_days
        # also ensure the period length matches the inclusive calculation
        assert (period.end - period.start).days + 1 == expected_days
