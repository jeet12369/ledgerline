from decimal import Decimal

import pytest

from ledgerline.fees.waiver import monthly_fee, qualifies_for_waiver


def test_exact_threshold_waives_monthly_fee():
    """A spend exactly at the waiver threshold must waive the monthly fee."""
    spend = Decimal("500.00")
    # The waiver should apply when spend is equal to the threshold.
    assert qualifies_for_waiver(spend), "Exact threshold should qualify for waiver"
    assert monthly_fee(spend) == Decimal("0.00"), "Monthly fee must be waived at exact threshold"


def test_just_below_threshold_is_charged():
    """Spending just below the threshold must not waive the fee."""
    spend = Decimal("499.99")
    assert not qualifies_for_waiver(spend), "Just below threshold must not qualify"
    # The fee should be the base fee rounded to cents.
    assert monthly_fee(spend) == Decimal("9.99")  # base fee is £9.99, already in cents format
