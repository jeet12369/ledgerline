"""What tax is charged ON — the taxable base.

THE ORDER OF DISCOUNT AND TAX IS THE WHOLE QUESTION.

Tax is levied on the consideration actually paid, so a discount reduces the taxable base: a £120 item
with £20 off is taxed on £100, not on £120. Getting this backwards charges the customer tax on money
they never spent, and it is the single most common VAT complaint an e-commerce finance team receives —
"my coupon took £20 off but the VAT line is still 20% of the full price".

The inverse error is quieter and worse for the merchant: taxing after a discount that should not have
reduced the base (a manufacturer rebate, say) under-declares output tax to the revenue authority.
"""
from __future__ import annotations

from decimal import Decimal

from ..core.rounding import to_working


def taxable_base(gross_excl_tax: Decimal, discount: Decimal = Decimal("0.00")) -> Decimal:
    """The amount tax is charged on, after any consideration-reducing discount."""
    if discount < 0:
        raise ValueError("discount cannot be negative")
    base = Decimal(gross_excl_tax) - Decimal(discount)
    if base < 0:
        return Decimal("0.0000")
    return to_working(base)


def net_from_gross(gross_incl_tax: Decimal, rate: Decimal) -> Decimal:
    """Extract the net from a tax-INCLUSIVE amount.

    Kept at working precision deliberately. The caller quantizes once, at the end; dividing out the tax
    and rounding to cents here makes the line total stop reconciling against the invoice total.
    """
    return to_working(Decimal(gross_incl_tax) / (Decimal("1") + Decimal(rate)))
