import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_period_excludes_march_days():
    """The February 2024 period must NOT contain any March dates."""
    feb = month_period(2024, 2)
    # March 1st and 2nd should be outside the period
    assert not feb.contains(datetime(2024, 3, 1))
    assert not feb.contains(datetime(2024, 3, 2))


def test_february_label_is_correct():
    """The label for February 2024 must end on the last day of February (29th, leap year)."""
    feb = month_period(2024, 2)
    assert feb.label() == "2024-02-01..2024-02-29"


def test_april_period_excludes_may_day():
    """The April 2024 period must NOT contain May 1st."""
    apr = month_period(2024, 4)
    assert not apr.contains(datetime(2024, 5, 1))


def test_april_label_is_correct():
    """The label for April 2024 must end on April 30th."""
    apr = month_period(2024, 4)
    assert apr.label() == "2024-04-01..2024-04-30"
