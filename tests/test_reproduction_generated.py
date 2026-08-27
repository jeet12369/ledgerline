import pytest
from decimal import Decimal

from ledgerline.tax.calculator import tax_for_invoice


def test_invoice_vat_calculated_on_discounted_amount():
    """
    An invoice of £120 with a £20 credit (discount) should be taxed on the
    amount actually paid (£100), not on the original gross amount.
    With a 20 % VAT rate (GB standard), the expected VAT is £20.00 and the
    gross total should be £120.00.
    """
    # One line: gross amount £120, standard category, £20 discount applied
    lines = [(Decimal("120.00"), "standard", Decimal("20.00"))]

    invoice_tax = tax_for_invoice(lines, "GB")

    assert invoice_tax.net == Decimal("100.00")   # amount after discount
    assert invoice_tax.tax == Decimal("20.00")    # 20 % of £100
    assert invoice_tax.gross == Decimal("120.00")  # net + tax
    # The rate seen should be the standard GB rate
    assert invoice_tax.rate == Decimal("0.20")
