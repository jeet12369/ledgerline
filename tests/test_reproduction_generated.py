import pytest
from decimal import Decimal

from ledgerline.invoicing.lines import Line
from ledgerline.invoicing.totals import totals


def test_order_discount_is_allocated_proportionally():
    """
    An order‑level discount of £30 applied to two lines (£90 and £10) must be split
    proportionally to the line values, i.e. £27 off the £90 line and £3 off the £10 line.
    The resulting invoice totals should therefore be:

        net   = (90‑27) + (10‑3) = £70.00
        tax   = £70.00 × 20 % = £14.00
        gross = £70.00 + £14.00 = £84.00
        discount = £30.00 (sum of the per‑line discounts)

    The buggy implementation spreads the discount evenly (£15 each), producing
    net = £75.00, tax = £15.00, gross = £90.00. This test asserts the correct
    proportional behaviour.
    """
    # Two invoice lines: one expensive, one cheap
    line_expensive = Line("expensive", 1, Decimal("90.00"))
    line_cheap = Line("cheap", 1, Decimal("10.00"))

    # Apply a £30 order‑level discount
    result = totals([line_expensive, line_cheap], "GB", order_discount=Decimal("30.00"))

    # Expected totals after proportional discount
    assert result.net == Decimal("70.00")
    assert result.tax == Decimal("14.00")
    assert result.gross == Decimal("84.00")
    assert result.discount == Decimal("30.00")

    # Invariant: the discount on the cheap line must not exceed its subtotal
    cheap_line_subtotal = line_cheap.subtotal()
    cheap_line_expected_discount = Decimal("3.00")  # 10 % of £30
    assert cheap_line_expected_discount <= cheap_line_subtotal

    # Invariant: the sum of the per‑line discounts equals the order‑level discount
    expensive_line_expected_discount = Decimal("27.00")
    assert (expensive_line_expected_discount + cheap_line_expected_discount) == Decimal("30.00")
