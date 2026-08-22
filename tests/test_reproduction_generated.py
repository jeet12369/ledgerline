import pytest
from ledgerline.core.money import Money
from ledgerline.fees.schedule import STANDARD, calculate_fee, effective_rate


def test_fee_for_fifty_thousand_usd_matches_contract():
    """
    A $50,000 payment should be charged according to the tiered schedule:
    - first $10,000 at the higher tier rate
    - the remainder at the lower tier rate
    plus the fixed component.
    The contract yields a fee of $800.30, not $900.30.
    """
    amount = Money.from_major("50000.00", "USD")
    fee = calculate_fee(amount, STANDARD)
    expected_fee = Money.from_major("800.30", "USD")
    assert fee == expected_fee, f"Expected fee {expected_fee}, got {fee}"


def test_effective_rate_jumps_at_tier_boundary():
    """
    The schedule has a tier boundary around $10,000.
    Payments just below and just above that boundary must have different
    effective rates, with the smaller payment paying a higher rate.
    """
    low_amount = Money.from_major("9999.00", "USD")
    high_amount = Money.from_major("10001.00", "USD")

    low_rate = effective_rate(low_amount, STANDARD)
    high_rate = effective_rate(high_amount, STANDARD)

    assert low_rate > high_rate, (
        f"Effective rate should decrease after the tier boundary: "
        f"{low_rate} (for $9,999) not greater than {high_rate} (for $10,001)"
    )
    assert low_rate != high_rate, "Effective rates on either side of the tier boundary must differ"
