import pytest
from decimal import Decimal

from ledgerline.core.money import Money
from ledgerline.fees.schedule import calculate_fee, effective_rate, STANDARD


def test_fee_calculation_50000_matches_tiered_schedule():
    """
    The contract defines a three‑tier schedule:
        • first $1,000  @ 2.9%
        • next $9,000   @ 2.4%
        • remainder     @ 1.8%
        • plus a fixed $0.30 per transaction

    For a $50,000 payment the fee should be:
        1,000 × 0.029 = 29.00
        9,000 × 0.024 = 216.00
        40,000 × 0.018 = 720.00
        fixed = 0.30
        total = 965.30 USD
    """
    amount = Money.from_major("50000.00", "USD")
    expected_fee = Money.from_major("965.30", "USD")
    assert calculate_fee(amount, STANDARD) == expected_fee


def test_effective_rate_is_continuous_across_tier_boundary():
    """
    The effective rate (fee / amount) must not jump dramatically at the $10,000 boundary.
    With the correct marginal tiering the rates for $9,999 and $10,001 differ only by a few
    basis points.  A difference larger than 0.1 % (0.001 as a decimal) indicates the schedule
    is being applied as a flat rate per tier rather than marginally.
    """
    amt_below = Money.from_major("9999.00", "USD")
    amt_above = Money.from_major("10001.00", "USD")

    rate_below = effective_rate(amt_below, STANDARD)
    rate_above = effective_rate(amt_above, STANDARD)

    diff = abs(rate_above - rate_below)
    assert diff < Decimal("0.001")
