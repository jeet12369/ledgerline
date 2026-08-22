import calendar
import pytest
from datetime import date, datetime, timezone, time, timedelta

from ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_and_march_do_not_overlap_non_leap_year():
    feb = month_period(2021, 2)
    mar = month_period(2021, 3)

    # February should end on the 28th
    assert feb.end == date(2021, 2, 28)
    # March should start on the 1st
    assert mar.start == date(2021, 3, 1)

    # No overlap: the day after February's end is March's start
    assert feb.end + timedelta(days=1) == mar.start

    # UTC bounds: the high bound of February is exactly midnight of March 1
    lo, hi = feb.as_utc_bounds()
    assert lo == datetime(2021, 2, 1, 0, 0, tzinfo=timezone.utc)
    assert hi == datetime(2021, 3, 1, 0, 0, tzinfo=timezone.utc)


def test_february_in_leap_year():
    feb = month_period(2020, 2)
    assert feb.end == date(2020, 2, 29)
    # Ensure the period length matches calendar.monthrange
    days_in_month = calendar.monthrange(2020, 2)[1]
    assert feb.days() == days_in_month


def test_previous_month_across_year_boundary():
    # January 2022 -> previous month should be December 2021
    jan_2022 = date(2022, 1, 15)
    prev = previous_month(jan_2022)
    assert prev.start == date(2021, 12, 1)
    assert prev.end == date(2021, 12, 31)

    # March 2021 -> previous month should be February 2021
    mar_2021 = date(2021, 3, 5)
    prev_feb = previous_month(mar_2021)
    assert prev_feb.start == date(2021, 2, 1)
    assert prev_feb.end == date(2021, 2, 28)


def test_month_period_invalid_month():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_quarter_period_days_sum_of_three_months():
    for year, quarter in [(2021, 1), (2021, 2), (2021, 3), (2021, 4), (2020, 1)]:
        qp = quarter_period(year, quarter)
        # Compute expected days by summing the three constituent months
        first_month = (quarter - 1) * 3 + 1
        expected_days = sum(
            calendar.monthrange(year, m)[1] for m in range(first_month, first_month + 3)
        )
        assert qp.days() == expected_days
        # Ensure the period covers exactly those months without gaps or overlaps
        assert qp.start == date(year, first_month, 1)
        last_month = first_month + 2
        last_day = calendar.monthrange(year, last_month)[1]
        assert qp.end == date(year, last_month, last_day)


def test_month_period_days_invariant():
    # Invariant: month_period.days() equals the number of days reported by calendar.monthrange
    for year, month in [(2021, 1), (2021, 2), (2020, 2), (2021, 4), (2021, 12)]:
        mp = month_period(year, month)
        expected = calendar.monthrange(year, month)[1]
        assert mp.days() == expected
        # Also check that the period length matches the difference between end and start inclusive
        assert (mp.end - mp.start).days + 1 == expected
