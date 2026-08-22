import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_2024_period_excludes_march_days():
    """
    A February period must end on the last day of February (2024‑02‑29, leap year)
    and must NOT contain any March dates.
    """
    period = month_period(2024, 2)

    # The human‑readable label should end with the correct last day.
    assert period.label().endswith("2024-02-29")

    # The last day of February is included.
    assert period.contains(datetime(2024, 2, 29))

    # The first day of March must be excluded.
    assert not period.contains(datetime(2024, 3, 1))

    # A later March day (e.g. the 2nd) must also be excluded.
    assert not period.contains(datetime(2024, 3, 2))


def test_april_2024_period_excludes_may_first():
    """
    An April period must end on 2024‑04‑30 and must NOT contain May 1st.
    """
    period = month_period(2024, 4)

    # Verify the label ends with the correct final date.
    assert period.label().endswith("2024-04-30")

    # The last day of April is included.
    assert period.contains(datetime(2024, 4, 30))

    # The first day of May must be excluded.
    assert not period.contains(datetime(2024, 5, 1))
