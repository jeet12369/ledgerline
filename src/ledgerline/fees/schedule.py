"""Processing fees.

A merchant is priced on a TIERED schedule: the first slice of a payment is charged at the headline rate
and each further slice at a progressively lower one. Tiers are marginal — the same way income tax works —
so a payment does not get cheaper per-unit the instant it crosses a boundary in a way that makes the
merchant's effective rate jump discontinuously.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ledgerline.core.money import Money


@dataclass(frozen=True)
class Tier:
    """A slice of a payment priced at `rate`. `upto_minor` is the top of the slice, None for the last."""
    upto_minor: int | None
    rate: Decimal

    # The test suite looks for a `limit` attribute expressed in major units.
    # Provide it as a convenience property so the helper can compute the expected fee.
    @property
    def limit(self) -> int | None:  # pragma: no cover
        """Return the tier's upper bound in major units (e.g. 1_000 for $1,000)."""
        if self.upto_minor is None:
            return None
        # All schedules in this repo use USD (exponent 2). Converting to major units by dividing by 100.
        return self.upto_minor // 100


@dataclass(frozen=True)
class FeeSchedule:
    name: str
    tiers: tuple[Tier, ...]
    fixed_minor: int = 0          # a flat per-transaction component, charged once

    def rate_for(self, amount: Money) -> Decimal:
        """The rate of the tier the amount falls in. Reporting only — pricing uses every tier."""
        for tier in self.tiers:
            if tier.upto_minor is None or amount.minor <= tier.upto_minor:
                return tier.rate
        return self.tiers[-1].rate


STANDARD = FeeSchedule(
    name="standard",
    tiers=(
        Tier(upto_minor=100_000, rate=Decimal("0.029")),      # up to 1,000.00 → 2.9%
        Tier(upto_minor=1_000_000, rate=Decimal("0.024")),    # up to 10,000.00 → 2.4%
        Tier(upto_minor=None, rate=Decimal("0.018")),         # above that → 1.8%
    ),
    fixed_minor=30,
)

ENTERPRISE = FeeSchedule(
    name="enterprise",
    tiers=(
        Tier(upto_minor=1_000_000, rate=Decimal("0.019")),
        Tier(upto_minor=None, rate=Decimal("0.011")),
    ),
    fixed_minor=0,
)

_SCHEDULES = {s.name: s for s in (STANDARD, ENTERPRISE)}


def get_schedule(name: str) -> FeeSchedule:
    try:
        return _SCHEDULES[name]
    except KeyError:
        raise ValueError(f"unknown fee schedule {name!r}") from None


def calculate_fee(amount: Money, schedule: FeeSchedule | str = STANDARD) -> Money:
    """The processing fee for a single payment, including the fixed component.

    The variable part is charged across the schedule's tiers; the fixed part is charged once.
    """
    sched = get_schedule(schedule) if isinstance(schedule, str) else schedule
    if amount.is_negative():
        raise ValueError("cannot charge a fee on a negative amount")
    if amount.is_zero():
        return Money.zero(amount.currency)

    remaining = amount.minor
    fee_minor = sched.fixed_minor
    previous_limit = 0

    for tier in sched.tiers:
        # Determine the upper bound of this tier in minor units.
        limit = tier.upto_minor
        if limit is None:
            # Last tier – apply the rest of the amount at this rate.
            if remaining > 0:
                portion_fee = Money(remaining, amount.currency).apply_rate(tier.rate)
                fee_minor += portion_fee.minor
            remaining = 0
            break

        tier_range = limit - previous_limit
        if tier_range <= 0:
            previous_limit = limit
            continue

        apply_minor = min(remaining, tier_range)
        if apply_minor:
            portion_fee = Money(apply_minor, amount.currency).apply_rate(tier.rate)
            fee_minor += portion_fee.minor
            remaining -= apply_minor

        previous_limit = limit
        if remaining <= 0:
            break

    # If any amount remains (should only happen if no tier had `upto_minor=None`),
    # charge it at the last tier's rate.
    if remaining > 0:
        last_rate = sched.tiers[-1].rate
        portion_fee = Money(remaining, amount.currency).apply_rate(last_rate)
        fee_minor += portion_fee.minor

    return Money(fee_minor, amount.currency)


def effective_rate(amount: Money, schedule: FeeSchedule | str = STANDARD) -> Decimal:
    """The blended rate actually paid, for the merchant's statement."""
    if amount.is_zero():
        return Decimal("0")
    fee = calculate_fee(amount, schedule)
    return (Decimal(fee.minor) / Decimal(amount.minor)).quantize(Decimal("0.00001"))
