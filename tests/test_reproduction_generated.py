import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_2024_period_excludes_march_days():
    """February period should end on Feb 29 2024 and must not contain March 1‑2."""
    period = month_period(2024, 2)

    # The label should reflect the correct inclusive end date.
    assert period.label() == "2024-02-01..2024-02-29"

    # March dates must be excluded.
    assert not period.contains(datetime(2024, 3, 1))
    assert not period.contains(datetime(2024, 3, 2))


def test_april_2024_period_excludes_may_first():
    """April period should end on Apr 30 2024 and must not contain May 1."""
    period = month_period(2024, 4)

    # The label should reflect the correct inclusive end date.
    assert period.label() == "2024-04-01..2024-04-30"

    # May 1 must be excluded.
    assert not period.contains(datetime(2024, 5, 1))
