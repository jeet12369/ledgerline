import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_period_excludes_march_first():
    """February period must NOT contain any day of March."""
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 1))


def test_february_period_excludes_march_second():
    """February period must NOT contain March 2nd either."""
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 2))


def test_april_period_excludes_may_first():
    """April period must stop at April 30 and not include May 1."""
    period = month_period(2024, 4)
    assert not period.contains(datetime(2024, 5, 1))


def test_march_period_includes_march_first():
    """Sanity check: a correctly‑behaving month (March) should include its first day."""
    period = month_period(2024, 3)
    assert period.contains(datetime(2024, 3, 1))
