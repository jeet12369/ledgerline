import calendar
from datetime import date, datetime

import pytest

from ledgerline.reporting.periods import month_period


def _expected_last_day(year: int, month: int) -> date:
    """Return the last calendar day for the given month/year."""
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, last_day)


def test_february_period_bounds_and_excludes_next_month():
    """February period must end on Feb 29 2024 and must NOT contain March 1 or March 2."""
    period = month_period(2024, 2)

    # Expected start and end dates
    assert period.start == date(2024, 2, 1)
    assert period.end == _expected_last_day(2024, 2)

    # The label should reflect the correct inclusive range
    assert period.label() == "2024-02-01..2024-02-29"

    # Dates from the following month must be excluded
    assert not period.contains(datetime(2024, 3, 1))
    assert not period.contains(datetime(2024, 3, 2))


def test_march_period_is_correct_and_excludes_april_first():
    """March period must end on Mar 31 2024 and must NOT contain April 1."""
    period = month_period(2024, 3)

    # Expected start and end dates
    assert period.start == date(2024, 3, 1)
    assert period.end == _expected_last_day(2024, 3)

    # The label should reflect the correct inclusive range
    assert period.label() == "2024-03-01..2024-03-31"

    # April 1 must be excluded
    assert not period.contains(datetime(2024, 4, 1))
