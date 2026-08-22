import pytest
from decimal import Decimal

from ledgerline.core.money import Money
from ledgerline.fees.schedule import STANDARD, calculate_fee, effective_rate


def _manual_fee(amount: Money) -> Money:
    """
    Compute the correct fee for ``amount`` using the tiered schedule definition.
    This mirrors the intended contract logic: each tier is applied only to the
    portion of the amount that falls within that tier, then the fixed component
    is added once.
    """
    schedule = STANDARD
    remaining = amount.minor
    prev_limit = 0
    variable_fee = Money.zero(amount.currency)

    for tier in schedule.tiers:
        # Determine the upper bound for this tier in minor units.
        tier_limit = tier.upto_minor if tier.upto_minor is not None else remaining + prev_limit
        # Portion of the amount that belongs to this tier.
        portion = min(remaining, tier_limit - prev_limit)
        if portion <= 0:
            break
        portion_money = Money(portion, amount.currency)
        variable_fee = variable_fee + portion_money.apply_rate(tier.rate)
        remaining -= portion
        prev_limit = tier_limit
        if remaining <= 0:
            break

    # Add the fixed per‑transaction component.
    total_minor = variable_fee.minor + schedule.fixed_minor
    return Money(total_minor, amount.currency)


def test_calculate_fee_uses_marginal_tiers():
    """
    A $50,000 payment should be charged according to the tiered schedule,
    not a single flat rate.  The expected fee is derived by applying each
    tier marginally (see the contract description in the ticket).
    """
    amount = Money.from_major("50000.00", "USD")
    expected_fee = _manual_fee(amount)
    actual_fee = calculate_fee(amount, STANDARD)
    assert actual_fee == expected_fee, (
        f"Fee mismatch for ${amount.to_major():,.2f}: "
        f"expected {expected_fee.to_major():,.2f}, got {actual_fee.to_major():,.2f}"
    )


def test_effective_rate_continuity_around_boundary():
    """
    Payments just below and just above a tier boundary (e.g. $9,999 and $10,001)
    must have very similar effective rates.  A discontinuity indicates the
    schedule is being applied as a flat rate rather than marginally.
    """
    below = Money.from_major("9999.00", "USD")
    above = Money.from_major("10001.00", "USD")

    rate_below = effective_rate(below, STANDARD)
    rate_above = effective_rate(above, STANDARD)

    # The rates should not differ by more than 0.05 % (0.0005 as a decimal).
    diff = abs(rate_above - rate_below)
    assert diff < Decimal("0.0005"), (
        f"Effective rate jumps across the $10,000 boundary: "
        f"{rate_below} vs {rate_above} (diff {diff})"
    )
