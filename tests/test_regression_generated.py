import calendar
from datetime import date, datetime, timezone

import pytest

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

    lo, hi = p.as_utc_bounds()
    assert lo == datetime(2021, 2, 1, 0, 0, 0, tzinfo=timezone.utc)
    assert hi == datetime(2021, 3, 1, 0, 0, 0, tzinfo=timezone.utc)


def test_february_leap():
    p = month_period(2020, 2)  # 2020 is a leap year
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29

    lo, hi = p.as_utc_bounds()
    assert lo == datetime(2020, 2, 1, 0, 0, 0, tzinfo=timezone.utc)
    assert hi == datetime(2020, 3, 1, 0, 0, 0, tzinfo=timezone.utc)


def test_previous_month_regular():
    today = date(2021, 3, 15)
    p = previous_month(today)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)


def test_previous_month_cross_year():
    today = date(2021, 1, 5)
    p = previous_month(today)
    assert p.start == date(2020, 12, 1)
    assert p.end == date(2020, 12, 31)


def test_month_period_invalid_month():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_quarter_period_invalid_quarter():
    with pytest.raises(PeriodError):
        quarter_period(2021, 0)
    with pytest.raises(PeriodError):
        quarter_period(2021, 5)


def test_month_period_days_match_calendar():
    for y, m in [(2020, 2), (2021, 2), (2021, 4), (2022, 12), (2023, 1)]:
        p = month_period(y, m)
        assert p.days() == calendar.monthrange(y, m)[1]


def test_quarter_period_days_sum_of_months():
    for y, q in [(2021, 1), (2021, 2), (2020, 4), (2023, 3)]:
        qp = quarter_period(y, q)
        first_month = (q - 1) * 3 + 1
        total_days = sum(calendar.monthrange(y, m)[1] for m in range(first_month, first_month + 3))
        assert qp.days() == total_days
