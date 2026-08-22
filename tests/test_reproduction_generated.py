import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_2024_period_excludes_march_1():
    """February period should NOT contain March 1st, which would cause duplicate days."""
    feb_period = month_period(2024, 2)
    assert not feb_period.contains(datetime(2024, 3, 1)), (
        "February 2024 period incorrectly includes March 1st"
    )


def test_february_2024_period_excludes_march_2():
    """February period should NOT contain March 2nd, which would cause duplicate days."""
    feb_period = month_period(2024, 2)
    assert not feb_period.contains(datetime(2024, 3, 2)), (
        "February 2024 period incorrectly includes March 2nd"
    )


def test_april_2024_period_excludes_may_1():
    """April period should NOT contain May 1st, which would cause duplicate days."""
    apr_period = month_period(2024, 4)
    assert not apr_period.contains(datetime(2024, 5, 1)), (
        "April 2024 period incorrectly includes May 1st"
    )
