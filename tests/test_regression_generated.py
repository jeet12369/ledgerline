import pytest
from datetime import date, timedelta, timezone

from src.ledgerline.reporting.periods import (
    month_period,
    quarter_period,
    previous_month,
    PeriodError,
)


def test_february_non_leap():
    p = month_period(2021, 2)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28


def test_february_leap():
    p = month_period(2020, 2)
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29


def test_months_do_not_overlap():
    feb = month_period(2021, 2)
    mar = month_period(2021, 3)
    # February ends before March starts
    assert feb.end < mar.start
    # UTC bounds are half‑open and contiguous
    _, feb_hi = feb.as_utc_bounds()
    mar_lo, _ = mar.as_utc_bounds()
    assert feb_hi == mar_lo


def test_previous_month_edge():
    today = date(2021, 3, 15)
    prev = previous_month(today)
    assert prev == month_period(2021, 2)


def test_quarter_period():
    q1 = quarter_period(2021, 1)
    assert q1.start == date(2021, 1, 1)
    assert q1.end == date(2021, 3, 31)
    # days() matches the calendar difference
    expected_days = (q1.end - q1.start).days + 1
    assert q1.days() == expected_days


def test_as_utc_bounds_invariant():
    for y, m in [(2021, 1), (2020, 2), (2021, 12)]:
        p = month_period(y, m)
        lo, hi = p.as_utc_bounds()
        # half‑open interval length equals number of days in the period
        assert hi - lo == timedelta(days=p.days())
        # bounds are UTC‑aware
        assert lo.tzinfo is timezone.utc
        assert hi.tzinfo is timezone.utc


def test_invalid_month():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_invalid_quarter():
    with pytest.raises(PeriodError):
        quarter_period(2021, 0)
    with pytest.raises(PeriodError):
        quarter_period(2021, 5)
