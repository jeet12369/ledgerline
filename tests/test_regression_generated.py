import pytest
from decimal import Decimal

from src.ledgerline.tax import calculator as calc
from src.ledgerline.tax import base as base_mod


@pytest.fixture(autouse=True)
def patch_rate_and_base(monkeypatch):
    """Force deterministic tax rate and base calculation for all tests."""
    monkeypatch.setattr(calc, "rate_for", lambda jurisdiction, category: Decimal("0.20"))
    monkeypatch.setattr(base_mod, "taxable_base", lambda amount, discount: amount - discount)


def test_tax_for_line_applies_discount():
    line = calc.tax_for_line(Decimal("100.00"), "any", discount=Decimal("20.00"))
    assert line.net == Decimal("80.00")
    assert line.tax == Decimal("16.00")
    assert line.gross == Decimal("96.00")
    assert line.rate == Decimal("0.20")


def test_tax_for_invoice_applies_discounts():
    lines = [
        (Decimal("100.00"), "standard", Decimal("20.00")),  # net 80.00
        (Decimal("50.00"), "standard", Decimal("0.00")),   # net 50.00
    ]
    result = calc.tax_for_invoice(lines, "any")
    assert result.net == Decimal("130.00")   # 80 + 50
    assert result.tax == Decimal("26.00")    # 130 * 0.20
    assert result.gross == Decimal("156.00") # 130 + 26
    assert result.rate == Decimal("0.20")


def test_tax_line_gross_consistency():
    """Invariant: gross must always equal net + tax for any inputs."""
    test_cases = [
        (Decimal("100.00"), Decimal("0.00")),
        (Decimal("200.00"), Decimal("20.00")),
        (Decimal("0.99"), Decimal("0.49")),
        (Decimal("1234.56"), Decimal("34.56")),
        (Decimal("0.01"), Decimal("0.00")),
    ]
    for amount, discount in test_cases:
        line = calc.tax_for_line(amount, "any", discount=discount)
        assert line.gross == line.net + line.tax
