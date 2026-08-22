import pytest
from datetime import datetime, timezone

from ledgerline.reporting.periods import month_period


def test_february_2024_month_period_label_is_correct():
    """February 2024 should cover only the days of February (leap year)."""
    period = month_period(2024, 2)
    assert period.label() == "2024-02-01..2024-02-29"


def test_february_2024_month_period_excludes_march_days():
    """The February period must not contain any March dates."""
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 1, tzinfo=timezone.utc))
    assert not period.contains(datetime(2024, 3, 2, tzinfo=timezone.utc))


def test_april_2024_month_period_label_is_correct():
    """April 2024 should end on April 30, not spill into May."""
    period = month_period(2024, 4)
    assert period.label() == "2024-04-01..2024-04-30"


def test_april_2024_month_period_excludes_may_first():
    """The April period must not contain May 1st."""
    period = month_period(2024, 4)
    assert not period.contains(datetime(2024, 5, 1, tzinfo=timezone.utc))


def test_january_2024_month_period_label_is_correct():
    """January is a control month that should be correct."""
    period = month_period(2024, 1)
    assert period.label() == "2024-01-01..2024-01-31"
