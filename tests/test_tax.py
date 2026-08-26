"""Tax rates, base and calculation."""
from decimal import Decimal

import pytest

from ledgerline.tax.base import net_from_gross, taxable_base
from ledgerline.tax.calculator import tax_for_invoice, tax_for_line
from ledgerline.tax.rates import UnknownRate, is_zero_rated, rate_for


def test_known_rate():
    assert rate_for("GB", "standard") == Decimal("0.20")


def test_unknown_rate_raises_rather_than_defaulting():
    with pytest.raises(UnknownRate):
        rate_for("ZZ", "standard")


def test_zero_rating():
    assert is_zero_rated("GB", "zero")


def test_taxable_base_never_negative():
    assert taxable_base(Decimal("10.00"), Decimal("25.00")) == Decimal("0.0000")


def test_net_from_gross():
    assert net_from_gross(Decimal("120.00"), Decimal("0.20")) == Decimal("100.0000")


def test_line_tax_at_standard_rate():
    line = tax_for_line(Decimal("100.00"), "GB")
    assert line.tax == Decimal("20.00")
    assert line.gross == Decimal("120.00")


def test_invoice_totals_add_up():
    inv = tax_for_invoice([(Decimal("10.00"), "standard", Decimal("0.00")),
                           (Decimal("20.00"), "standard", Decimal("0.00"))], "GB")
    assert inv.net == Decimal("30.00")
    assert inv.gross == inv.net + inv.tax
