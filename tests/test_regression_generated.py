import calendar
import pytest
from datetime import date, datetime, timezone

from ledgerline.reporting.periods import (
    PeriodError,
    month_period,
    quarter_period,
    previous_month,
)


def test_february_nonleap():
    p = month_period(2021, 2)
    assert p.start == date(2021, 2, 1)
    assert p.end == date(2021, 2, 28)
    assert p.days() == 28
    assert p.contains(date(2021, 2, 1))
    assert p.contains(datetime(2021, 2, 28, 12, 0, tzinfo=timezone.utc))
    assert not p.contains(date(2021, 3, 1))


def test_february_leap():
    p = month_period(2020, 2)
    assert p.start == date(2020, 2, 1)
    assert p.end == date(2020, 2, 29)
    assert p.days() == 29
    assert p.contains(date(2020, 2, 29))
    assert not p.contains(date(2020, 3, 1))


def test_as_utc_bounds_no_overlap():
    feb = month_period(2021, 2)
    mar = month_period(2021, 3)
    lo_feb, hi_feb = feb.as_utc_bounds()
    lo_mar, hi_mar = mar.as_utc_bounds()
    # The high bound of February should be exactly the low bound of March
    assert hi_feb == lo_mar
    # Verify the concrete UTC instant for the February high bound
    assert hi_feb == datetime(2021, 3, 1, 0, 0, tzinfo=timezone.utc)
    # Ensure the low bound of February is the start of the month
    assert lo_feb == datetime(2021, 2, 1, 0, 0, tzinfo=timezone.utc)


def test_previous_month():
    today = date(2021, 3, 15)
    prev = previous_month(today)
    expected = month_period(2021, 2)
    assert prev == expected


def test_month_period_days_match_calendar():
    for y, m in (
        (2021, 1),
        (2021, 2),
        (2020, 2),
        (2022, 4),
        (2023, 12),
    ):
        p = month_period(y, m)
        assert p.days() == calendar.monthrange(y, m)[1]


def test_invalid_month_error():
    with pytest.raises(PeriodError):
        month_period(2021, 0)
    with pytest.raises(PeriodError):
        month_period(2021, 13)


def test_invalid_quarter_error():
    with pytest.raises(PeriodError):
        quarter_period(2021, 0)
    with pytest.raises(PeriodError):
        quarter_period(2021, 5)
