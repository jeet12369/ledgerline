"""Line and invoice level tax calculation."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.rounding import to_cents, to_working
from .base import taxable_base
from .rates import rate_for


@dataclass(frozen=True)
class TaxLine:
    net: Decimal
    tax: Decimal
    gross: Decimal
    rate: Decimal


def tax_for_line(amount_excl_tax: Decimal, jurisdiction: str, category: str = "standard",
                 discount: Decimal = Decimal("0.00")) -> TaxLine:
    """Tax one line. The base is net of any consideration-reducing discount."""
    rate = rate_for(jurisdiction, category)
    base = taxable_base(amount_excl_tax, discount)
    tax = to_working(base * rate)
    return TaxLine(net=to_cents(base), tax=to_cents(tax), gross=to_cents(base + tax), rate=rate)


def tax_for_invoice(lines: list, jurisdiction: str) -> TaxLine:
    """Tax a whole invoice.

    SUM THE BASES, THEN ROUND ONCE — do not round each line's tax and add those up.

    Rounding per line and summing accumulates up to half a cent of error per line, always in the same
    direction for a given rate. On a twenty-line invoice that is a visible discrepancy, and the customer
    who checks arrives at a different effective tax rate than the statutory one: "my cart says 4 x $2.50
    = $10.00, tax 7%, but the total is $10.72 — that's 7.2%, you are overcharging me."

    Each element of `lines` is (amount_excl_tax, category, discount).
    """
    total_base = Decimal("0.0000")
    total_tax = Decimal("0.0000")
    rate_seen = Decimal("0.00")
    for amount, category, discount in lines:
        rate = rate_for(jurisdiction, category)
        base = taxable_base(amount, discount)
        total_base += base
        total_tax += base * rate            # accumulate UNROUNDED, quantize once below
        rate_seen = rate
    total_tax = to_working(total_tax)
    return TaxLine(net=to_cents(total_base), tax=to_cents(total_tax),
                   gross=to_cents(total_base + total_tax), rate=rate_seen)
