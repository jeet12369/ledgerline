"""Invoice totals.

THE LINES MUST SUM TO THE TOTAL. An accounts-payable system reconciles them and rejects the invoice when
they disagree by a penny, so every rounding decision here is chosen to preserve that identity rather
than to be locally most accurate.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.rounding import allocate, to_cents
from ..tax.calculator import tax_for_invoice


@dataclass(frozen=True)
class InvoiceTotal:
    net: Decimal
    tax: Decimal
    gross: Decimal
    discount: Decimal


def totals(lines: list, jurisdiction: str, order_discount: Decimal = Decimal("0.00")) -> InvoiceTotal:
    """Total an invoice, applying an order-level discount across its lines.

    The order discount is allocated by line value and the residual cents are handed back, so the sum of
    the per-line discounts equals the order discount exactly. Without that the order-level figure and
    the line-level figures disagree, which is the discrepancy finance chases at month end.
    """
    subtotals = [ln.subtotal() for ln in lines]
    shares = (
        allocate(order_discount, subtotals)
        if order_discount > 0
        else [Decimal("0.00")] * len(lines)
    )
    taxed = tax_for_invoice(
        [(ln.subtotal(), ln.category, Decimal(ln.discount) + share)
         for ln, share in zip(lines, shares)],
        jurisdiction,
    )
    return InvoiceTotal(
        net=taxed.net,
        tax=taxed.tax,
        gross=taxed.gross,
        discount=to_cents(sum(shares) + sum(Decimal(ln.discount) for ln in lines)),
    )
