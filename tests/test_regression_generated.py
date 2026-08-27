import builtins
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ledgerline.invoicing import totals as totals_mod
from ledgerline.invoicing.totals import InvoiceTotal, totals


class DummyLine:
    def __init__(self, subtotal: Decimal, category: str, discount: Decimal = Decimal("0.00")):
        self._subtotal = subtotal
        self.category = category
        self.discount = discount

    def subtotal(self) -> Decimal:
        return self._subtotal


def test_order_discount_is_allocated_proportionally(monkeypatch):
    # Arrange: two lines with different subtotals
    line1 = DummyLine(Decimal("30.00"), "A")
    line2 = DummyLine(Decimal("70.00"), "B")
    lines = [line1, line2]

    order_discount = Decimal("10.00")
    jurisdiction = "test-jurisdiction"

    # Capture the arguments passed to tax_for_invoice
    captured = {}

    def fake_tax_for_invoice(tax_items, jur):
        # tax_items is a list of (subtotal, category, total_discount_for_line)
        captured["tax_items"] = tax_items
        captured["jurisdiction"] = jur
        # Return a simple object with the required attributes
        return SimpleNamespace(net=Decimal("0.00"), tax=Decimal("0.00"), gross=Decimal("0.00"))

    monkeypatch.setattr(totals_mod, "tax_for_invoice", fake_tax_for_invoice)

    # Act
    result: InvoiceTotal = totals(lines, jurisdiction, order_discount=order_discount)

    # Assert: discount field equals the order discount (no line‑level discounts)
    assert result.discount == order_discount

    # Compute the expected proportional shares using the real allocate function
    from ledgerline.core.rounding import allocate

    expected_shares = allocate(order_discount, [line1.subtotal(), line2.subtotal()])

    # Verify that tax_for_invoice received the correct per‑line discount values
    received_items = captured["tax_items"]
    assert len(received_items) == 2
    # each item: (subtotal, category, discount+share)
    assert received_items[0][0] == line1.subtotal()
    assert received_items[0][1] == line1.category
    assert received_items[0][2] == line1.discount + expected_shares[0]

    assert received_items[1][0] == line2.subtotal()
    assert received_items[1][1] == line2.category
    assert received_items[1][2] == line2.discount + expected_shares[1]

    # The shares must sum exactly to the order discount
    assert sum(expected_shares) == order_discount


def test_zero_order_discount_results_in_no_allocation(monkeypatch):
    # Arrange: three lines with arbitrary subtotals and line‑level discounts
    line1 = DummyLine(Decimal("10.00"), "X", Decimal("1.00"))
    line2 = DummyLine(Decimal("20.00"), "Y", Decimal("2.00"))
    line3 = DummyLine(Decimal("30.00"), "Z", Decimal("3.00"))
    lines = [line1, line2, line3]

    order_discount = Decimal("0.00")
    jurisdiction = "test-jurisdiction"

    captured = {}

    def fake_tax_for_invoice(tax_items, jur):
        captured["tax_items"] = tax_items
        captured["jurisdiction"] = jur
        return SimpleNamespace(net=Decimal("0.00"), tax=Decimal("0.00"), gross=Decimal("0.00"))

    monkeypatch.setattr(totals_mod, "tax_for_invoice", fake_tax_for_invoice)

    # Act
    result: InvoiceTotal = totals(lines, jurisdiction, order_discount=order_discount)

    # Assert: the total discount equals the sum of the line‑level discounts
    expected_total_discount = sum(Decimal(l.discount) for l in lines)
    assert result.discount == expected_total_discount

    # Verify that tax_for_invoice received the original line discounts unchanged
    received_items = captured["tax_items"]
    assert len(received_items) == 3
    for line, item in zip(lines, received_items):
        assert item[0] == line.subtotal()
        assert item[1] == line.category
        # No extra share added because order_discount is zero
        assert item[2] == line.discount

    # Ensure the jurisdiction argument is passed through unchanged
    assert captured["jurisdiction"] == jurisdiction
