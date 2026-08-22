import pytest
from decimal import Decimal

from ledgerline.core.money import Money
from ledgerline.core.currency import get_currency
from ledgerline.fees.schedule import (
    STANDARD,
    calculate_fee,
    effective_rate,
)


def _expected_fee(amount: Money, schedule) -> Money:
    """
    Compute the fee by applying each tier marginally.
    This mirrors the contract definition and does **not** rely on
    ``calculate_fee`` (which is the function under test).
    """
    cur = amount.currency
    exponent = get_currency(cur).exponent
    fee_minor = schedule.fixed_minor
    remaining = amount.minor
    previous_limit_minor = 0

    # Helper to fetch tier attributes with fallback names
    def _get_limit(tier):
        for name in ("up_to", "max", "threshold", "limit", "max_amount"):
            if hasattr(tier, name):
                return getattr(tier, name)
        return None

    def _get_rate(tier):
        for name in ("rate", "percentage", "pct"):
            if hasattr(tier, name):
                return getattr(tier, name)
        return None

    for tier in schedule.tiers:
        limit = _get_limit(tier)
        rate = _get_rate(tier)
        if limit is None or rate is None:
            continue

        # ``limit`` is expressed in major units (e.g. 10_000.00)
        limit_minor = int(Decimal(limit) * (10 ** exponent))
        tier_range = limit_minor - previous_limit_minor
        if tier_range <= 0:
            continue

        apply_minor = min(remaining, tier_range)
        if apply_minor:
            portion = Money(apply_minor, cur)
            portion_fee = portion.apply_rate(rate)
            fee_minor += portion_fee.minor
            remaining -= apply_minor

        previous_limit_minor = limit_minor
        if remaining <= 0:
            break

    # Anything beyond the last defined tier is charged at the last tier's rate
    if remaining > 0:
        last_tier = schedule.tiers[-1]
        rate = _get_rate(last_tier)
        if rate is not None:
            portion = Money(remaining, cur)
            portion_fee = portion.apply_rate(rate)
            fee_minor += portion_fee.minor

    return Money(fee_minor, cur)


def test_fee_is_computed_using_marginal_tiers():
    """
    The contract specifies a tiered schedule. The implementation must apply each tier
    only to the portion of the amount that falls inside it. The current buggy code
    applies a single flat rate to the whole amount, which yields an incorrect fee
    for large payments (e.g. $50 000).
    """
    amount = Money.from_major("50000", "USD")
    expected = _expected_fee(amount, STANDARD)
    actual = calculate_fee(amount, STANDARD)

    # The fee must match the marginal‑tier calculation.
    assert actual.minor == expected.minor

    # The buggy implementation charged $900.30 → 90030 minor units.
    # Ensure we are not accidentally passing the bug.
    assert actual.minor != 90030


def test_effective_rate_is_continuous_across_tier_boundary():
    """
    A payment just below a tier boundary (e.g. $9 999) and just above it
    (e.g. $10 001) should have very similar effective rates.  If the code
    applies the higher tier rate to the whole amount, the effective rate
    jumps dramatically, which is the behaviour reported in the ticket.
    """
    below = Money.from_major("9999", "USD")
    above = Money.from_major("10001", "USD")

    rate_below = effective_rate(below, STANDARD)
    rate_above = effective_rate(above, STANDARD)

    # The difference must be smaller than one‑tenth of a percent.
    # This threshold is generous enough to accommodate rounding but
    # small enough to catch a flat‑rate jump.
    assert (rate_above - rate_below) < Decimal("0.001")
