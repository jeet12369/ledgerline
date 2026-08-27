from decimal import Decimal

import pytest

from ledgerline.tax.rates import rate_for, UnknownRate
from ledgerline.tax.calculator import tax_for_line, tax_for_invoice


def test_french_reduced_rate_is_5_5_percent():
    """
    The statutory reduced VAT rate in France is 5.5 % (0.055).
    The bug caused the system to use 5 % (0.05) instead.
    """
    assert rate_for("FR", "reduced") == Decimal("0.055")


def test_french_reduced_vat_calculation_on_line():
    """
    A €200 order at the French reduced rate should collect €11.00 VAT
    (200 × 0.055) and therefore have a gross total of €211.00.
    The buggy implementation returned €10.00 VAT.
    """
    line = tax_for_line(Decimal("200.00"), "FR", category="reduced")
    assert line.net == Decimal("200.00")
    assert line.tax == Decimal("11.00")
    assert line.gross == Decimal("211.00")
    # Invariant: tax equals net multiplied by the rate, rounded to cents.
    expected_tax = (line.net * Decimal("0.055")).quantize(Decimal("0.01"))
    assert line.tax == expected_tax


def test_french_reduced_vat_calculation_on_invoice():
    """
    The invoice‑level calculation must apply the same reduced rate.
    With a single €200 line the invoice tax should be €11.00 and gross €211.00.
    """
    invoice = tax_for_invoice(
        [(Decimal("200.00"), "reduced", Decimal("0.00"))],
        "FR",
    )
    assert invoice.net == Decimal("200.00")
    assert invoice.tax == Decimal("11.00")
    assert invoice.gross == Decimal("211.00")
    # Consistency check: invoice tax must match the line tax computed directly.
    line = tax_for_line(Decimal("200.00"), "FR", category="reduced")
    assert invoice.tax == line.tax
    assert invoice.gross == line.gross


def test_unknown_french_category_raises():
    """
    The system should raise UnknownRate for categories that are not defined.
    This ensures we are not silently falling back to an incorrect rate.
    """
    with pytest.raises(UnknownRate):
        rate_for("FR", "nonexistent_category")
