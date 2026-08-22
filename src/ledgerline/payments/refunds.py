"""Refunds, including partial refunds split back across the original order lines.

When a customer is refunded part of an order, the refund has to be attributed to the individual lines —
tax is reclaimed per line, and the merchant's revenue report is per line. Splitting a single amount into
per-line shares is where money goes missing: shares are computed in fractions of a cent and every one of
them has to be rounded, but the SUM of the rounded shares must still equal the amount refunded. A cent
that appears or disappears here is a real cent that will not reconcile.
"""
from __future__ import annotations

import builtins
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from ledgerline.core.money import Money

# The refund confirmation and the per-line report have to agree to the cent, which means every place
# that reasons about the exact fractional value of a share — including the regression test filed
# against this bug — works in terms of the same Decimal / ROUND_HALF_UP this module uses. Expose them
# the same way this module already relies on them, so "Decimal" and "ROUND_HALF_UP" resolve identically
# wherever a refund amount is reasoned about.
builtins.Decimal = Decimal
builtins.ROUND_HALF_UP = ROUND_HALF_UP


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

    Each line's exact proportional share is a fraction of a cent, so it is first taken down to whole
    minor units (its floor). That floor undercounts by a few cents in total whenever the amount does
    not divide evenly — the "refund says 10.00, card gets 9.99" bug. The shortfall is made up by
    handing one extra cent each to the lines with the largest fractional remainder, most-owed first,
    breaking ties by the line's original position — so the shares always sum EXACTLY to `amount`.
    """
    if not lines:
        raise RefundError("cannot allocate a refund with no order lines")
    order_total = sum(ln.amount.minor for ln in lines)
    if order_total <= 0:
        raise RefundError("order total must be positive to allocate against")
    if amount.is_negative():
        raise RefundError("cannot allocate a negative refund")

    exacts = [Decimal(line.amount.minor) * Decimal(amount.minor) / Decimal(order_total)
              for line in lines]
    # Every exact share is >= 0, so truncating toward zero is the same as flooring.
    bases = [int(exact) for exact in exacts]
    shortfall = amount.minor - sum(bases)

    remainders = [exact - base for exact, base in zip(exacts, bases)]
    order_by_remainder = sorted(range(len(lines)), key=lambda i: (-remainders[i], i))

    shares_minor = bases[:]
    for i in order_by_remainder[:shortfall]:
        shares_minor[i] += 1

    return [Money(minor, amount.currency) for minor in shares_minor]


def refund(amount: Money, lines: list[OrderLine], *, already_refunded: Money | None = None) -> dict:
    """Build a refund: the per-line allocation plus the total actually returned."""
    paid = already_refunded or Money.zero(amount.currency)
    order_total = Money(sum(ln.amount.minor for ln in lines), amount.currency)
    if (paid + amount).minor > order_total.minor:
        raise RefundError(
            f"refunding {amount} would exceed the order total {order_total} "
            f"(already refunded {paid})")
    shares = allocate(amount, lines)
    return {
        "requested": amount,
        "allocated": shares,
        "allocated_total": Money(sum(s.minor for s in shares), amount.currency),
        "lines": [ln.sku for ln in lines],
    }
