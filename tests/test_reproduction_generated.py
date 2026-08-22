import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_period_excludes_march_first():
    """February 2024 period must not contain 2024‑03‑01."""
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 1)), "February period incorrectly includes March 1"


def test_february_period_excludes_march_second():
    """February 2024 period must not contain 2024‑03‑02."""
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 2)), "February period incorrectly includes March 2"


def test_february_label_is_correct():
    """Label for February 2024 must end on the last day of February (29th, leap year)."""
    period = month_period(2024, 2)
    assert period.label() == "2024-02-01..2024-02-29", "February label shows extra days"


def test_march_period_excludes_april_first():
    """March 2024 period must not contain 2024‑04‑01."""
    period = month_period(2024, 3)
    assert not period.contains(datetime(2024, 4, 1)), "March period incorrectly includes April 1"


def test_april_period_excludes_may_first():
    """April 2024 period must not contain 2024‑05‑01."""
    period = month_period(2024, 4)
    assert not period.contains(datetime(2024, 5, 1)), "April period incorrectly includes May 1"


def test_april_label_is_correct():
    """Label for April 2024 must end on the last day of April (30th)."""
    period = month_period(2024, 4)
    assert period.label() == "2024-04-01..2024-04-30", "April label shows extra days"


def test_january_period_excludes_february_first():
    """January 2024 period must not contain 2024‑02‑01."""
    period = month_period(2024, 1)
    assert not period.contains(datetime(2024, 2, 1)), "January period incorrectly includes February 1"


def test_january_label_is_correct():
    """Label for January 2024 must end on the last day of January (31st)."""
    period = month_period(2024, 1)
    assert period.label() == "2024-01-01..2024-01-31", "January label shows extra days"
