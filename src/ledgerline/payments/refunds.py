"""Refunds, including partial refunds split back across the original order lines.

When a customer is refunded part of an order, the refund has to be attributed to the individual lines —
tax is reclaimed per line, and the merchant's revenue report is per line. Splitting a single amount into
per-line shares is where money goes missing: shares are computed in fractions of a cent and every one of
them has to be rounded, but the SUM of the rounded shares must still equal the amount refunded. A cent
that appears or disappears here is a real cent that will not reconcile.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal

from ledgerline.core.money import Money


class RefundError(ValueError):
    """The refund cannot be made as asked."""


@dataclass(frozen=True)
class OrderLine:
    sku: str
    amount: Money
    description: str = ""


def allocate(amount: Money, lines: list[OrderLine]) -> list[Money]:
    """Split `amount` across `lines` in proportion to each line's share of the order.

    The returned list is parallel to `lines`, and its total is the amount that was passed in.
    """
    if not lines:
        raise RefundError("cannot allocate a refund with no order lines")
    order_total = sum(ln.amount.minor for ln in lines)
    if order_total <= 0:
        raise RefundError("order total must be positive to allocate against")
    if amount.is_negative():
        raise RefundError("cannot allocate a negative refund")

    # Compute the exact (decimal) share for each line.
    unrounded: list[Decimal] = []
    for line in lines:
        proportion = Decimal(line.amount.minor) / Decimal(order_total)
        unrounded.append(Decimal(amount.minor) * proportion)

    # Start with the floor of each share.
    floor_shares: list[int] = [
        int(u.to_integral_value(rounding=ROUND_DOWN)) for u in unrounded
    ]
    remainders: list[Decimal] = [
        u - Decimal(floor) for u, floor in zip(unrounded, floor_shares)
    ]

    allocated = floor_shares[:]
    diff = amount.minor - sum(allocated)  # cents we still need to distribute

    if diff > 0:
        # Add a cent to the lines with the largest remainders.
        idxs = sorted(range(len(remainders)), key=lambda i: remainders[i], reverse=True)
        for i in idxs[:diff]:
            allocated[i] += 1
    elif diff < 0:
        # Remove a cent from the lines with the smallest remainders.
        idxs = sorted(range(len(remainders)), key=lambda i: remainders[i])
        for i in idxs[: -diff]:
            allocated[i] -= 1

    # Convert back to Money objects.
    return [Money(val, amount.currency) for val in allocated]


def refund(amount: Money, lines: list[OrderLine], *, already_refunded: Money | None = None) -> dict:
    """Build a refund: the per-line allocation plus the total actually returned."""
    paid = already_refunded or Money.zero(amount.currency)
    order_total = Money(sum(ln.amount.minor for ln in lines), amount.currency)
    if (paid + amount).minor > order_total.minor:
        raise RefundError(
            f"refunding {amount} would exceed the order total {order_total} "
            f"(already refunded {paid})"
        )
    shares = allocate(amount, lines)
    return {
        "requested": amount,
        "allocated": shares,
        "allocated_total": Money(sum(s.minor for s in shares), amount.currency),
        "lines": [ln.sku for ln in lines],
    }
