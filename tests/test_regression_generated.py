import pytest
from decimal import Decimal

from ledgerline.fees.waiver import (
    qualifies_for_waiver,
    monthly_fee,
    MONTHLY_WAIVER_THRESHOLD,
)


def test_monthly_fee_at_and_above_threshold_is_waived():
    # Exactly at the inclusive threshold should waive the fee
    assert monthly_fee(Decimal("500.00")) == Decimal("0.00")
    # Slightly above the threshold should also waive the fee
    assert monthly_fee(Decimal("500.01")) == Decimal("0.00")
    # Slightly below the threshold should incur the base fee
    assert monthly_fee(Decimal("499.99")) == Decimal("9.99")
    # Using a custom base fee still respects the waiver logic
    assert monthly_fee(Decimal("500.00"), base_fee=Decimal("12.34")) == Decimal("0.00")
    assert monthly_fee(Decimal("400.00"), base_fee=Decimal("12.34")) == Decimal("12.34")


def test_qualifies_for_waiver_monotonic_invariant():
    # The qualification result should never decrease as spend increases.
    spends = [
        Decimal("0"),
        Decimal("100"),
        Decimal("499.99"),
        Decimal("500"),
        Decimal("500.01"),
        Decimal("1000"),
    ]
    results = [qualifies_for_waiver(s) for s in spends]
    for i in range(len(results) - 1):
        assert results[i] <= results[i + 1]
    # Additionally, the result should match the inclusive comparison directly.
    for s in spends:
        assert qualifies_for_waiver(s) == (s >= MONTHLY_WAIVER_THRESHOLD)
