import pytest
from datetime import date, timedelta

from ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_non_leap():
    p = month_period(2021, 2)  # 2021 is not a leap year
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28

    # Ensure the next month starts after this period ends
    march = month_period(2021, 3)
    assert p.end < march.start
    assert p.end == date(2021, 2, 28)
    assert march.start == date(2021, 3, 1)


def test_february_leap_year():
    p = month_period(2020, 2)  # 2020 is a leap year
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29


def test_month_period_invalid_month():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_previous_month_simple():
    today = date(2021, 5, 15)
    prev = previous_month(today)
    assert prev.start == date(2021, 4, 1)
    assert prev.end == date(2021, 4, 30)


def test_previous_month_year_boundary():
    today = date(2021, 1, 10)
    prev = previous_month(today)
    assert prev.start == date(2020, 12, 1)
    assert prev.end == date(2020, 12, 31)


def test_as_utc_bounds_duration_matches_days():
    for y, m in [(2021, 1), (2020, 2), (2022, 12), (2023, 4)]:
        p = month_period(y, m)
        lo, hi = p.as_utc_bounds()
        assert hi - lo == timedelta(days=p.days())


def test_quarter_period_covers_three_months():
    for y, q in [(2021, 1), (2021, 2), (2020, 4), (2022, 3)]:
        qp = quarter_period(y, q)
        # sum of days of the three constituent months should equal quarter days
        first_month = (q - 1) * 3 + 1
        total = sum(month_period(y, m).days() for m in range(first_month, first_month + 3))
        assert qp.days() == total
        # start should be first day of first month, end last day of third month
        assert qp.start == date(y, first_month, 1)
        last_month = first_month + 2
        last_day = month_period(y, last_month).end.day
        assert qp.end == date(y, last_month, last_day)
