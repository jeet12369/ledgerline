import calendar
from datetime import datetime

import pytest

from ledgerline.reporting.periods import month_period, Period


def _expected_label(year: int, month: int) -> str:
    """Construct the correct label for a month period: start..end (inclusive)."""
    last_day = calendar.monthrange(year, month)[1]
    start = f"{year:04d}-{month:02d}-01"
    end = f"{year:04d}-{month:02d}-{last_day:02d}"
    return f"{start}..{end}"


def test_february_2024_month_period_label_and_excludes_next_month_day():
    """February period must end on Feb 29 (leap year) and must NOT contain March 1."""
    period: Period = month_period(2024, 2)

    # label should be exactly start..end for February 2024
    assert period.label() == _expected_label(2024, 2)

    # March 1st should be outside the February period
    march_first = datetime(2024, 3, 1, 12, 0, 0)  # time is irrelevant
    assert not period.contains(march_first)


def test_april_2024_month_period_label_and_excludes_next_month_day():
    """April period must end on Apr 30 and must NOT contain May 1."""
    period: Period = month_period(2024, 4)

    # label should be exactly start..end for April 2024
    assert period.label() == _expected_label(2024, 4)

    # May 1st should be outside the April period
    may_first = datetime(2024, 5, 1, 0, 0, 0)
    assert not period.contains(may_first)
