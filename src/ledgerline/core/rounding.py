"""Money rounding. One place, on purpose.

Every currency amount in this system is quantized here and nowhere else. That is not tidiness — a
rounding mode chosen twice is a rounding mode chosen inconsistently, and the difference between
ROUND_HALF_UP and ROUND_HALF_EVEN on a large book is real money that reconciliation has to chase.

Financial convention here is HALF-UP: 0.005 rounds to 0.01. Python's Decimal default is ROUND_HALF_EVEN
("banker's rounding"), which is correct for statistics and wrong for invoices, because it makes the
rounded total of a set of lines drift below their true sum.
"""
from __future__ import annotations

from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

CENTS = Decimal("0.01")
#: Intermediate precision. Percentages and tax ratios are computed at four places and quantized ONCE at
#: the end; rounding an intermediate to cents and then multiplying is how a total stops matching its
#: lines.
WORKING = Decimal("0.0001")


def to_cents(amount: Decimal) -> Decimal:
    """Quantize to two places, half-up. The single rounding point for customer-facing money."""
    return Decimal(amount).quantize(CENTS, rounding=ROUND_HALF_UP)


def to_working(amount: Decimal) -> Decimal:
    """Quantize to the intermediate precision used between steps of a calculation."""
    return Decimal(amount).quantize(WORKING, rounding=ROUND_HALF_UP)


def truncate_to_cents(amount: Decimal) -> Decimal:
    """Round DOWN to two places.

    Used only where the house must never round in its own favour — a discount we grant, a refund we
    owe. Rounding a discount up costs us; rounding it down costs the customer, so the direction is a
    policy decision and not an implementation detail.
    """
    return Decimal(amount).quantize(CENTS, rounding=ROUND_DOWN)


def split_evenly(amount: Decimal, parts: int) -> list:
    """Split an amount into `parts` shares that SUM EXACTLY to it.

    The naive split loses the remainder: 10.00 across 3 lines is 3.33 three times, which is 9.99. The
    last share absorbs the residual so the parts reconcile against the whole — the property an accounts
    payable system checks and rejects an invoice for failing.
    """
    if parts <= 0:
        raise ValueError("parts must be positive")
    amount = to_cents(amount)
    base = truncate_to_cents(amount / parts)
    shares = [base] * (parts - 1)
    shares.append(to_cents(amount - base * (parts - 1)))
    return shares


def allocate(amount: Decimal, weights: list) -> list:
    """Allocate an amount across weighted shares, largest-remainder, summing EXACTLY to the amount.

    Weighted allocation is where money goes missing. Each share is rounded down, which always leaves a
    residual of a few cents; those cents are then handed to the lines with the largest discarded
    fraction. Dropping that step is the classic "my £10 voucher only took £9.99 off" defect, and its
    second-order form — the order-level discount not equalling the sum of the line discounts — is what
    breaks reconciliation.
    """
    total_weight = sum(weights)
    if total_weight <= 0:
        return [Decimal("0.00")] * len(weights)

    amount = to_cents(amount)

    # Raw (unrounded) share for each weight
    raw = [Decimal(amount) * Decimal(w) / Decimal(total_weight) for w in weights]

    # Truncate each share to cents (round down)
    shares = [truncate_to_cents(r) for r in raw]

    # How many cents are left over after truncation?
    residual = amount - sum(shares)

    if residual > 0:
        # Compute the fractional remainder for each raw share
        fractions = [r - truncate_to_cents(r) for r in raw]

        # Order indices by descending fractional remainder (largest remainder first)
        order = sorted(range(len(fractions)), key=lambda i: fractions[i], reverse=True)

        step = Decimal("0.01")
        # Distribute the residual one cent at a time to the indices in the computed order,
        # looping over the order if more than one cent per index is needed.
        while residual > 0:
            for i in order:
                if residual <= 0:
                    break
                shares[i] += step
                residual -= step

    return shares
