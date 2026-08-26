"""Invoice lines, totals, numbering and credit notes."""
from decimal import Decimal

import pytest

from ledgerline.invoicing.credit_notes import allocate_credit, credit_for
from ledgerline.invoicing.lines import Line
from ledgerline.invoicing.numbering import format_number, next_number, parse_number
from ledgerline.invoicing.totals import totals


def test_line_subtotal():
    assert Line("widget", 3, Decimal("2.50")).subtotal() == Decimal("7.50")


def test_negative_quantity_rejected():
    with pytest.raises(ValueError):
        Line("widget", -1, Decimal("2.50")).subtotal()


def test_invoice_totals_reconcile():
    t = totals([Line("a", 1, Decimal("10.00")), Line("b", 2, Decimal("5.00"))], "GB")
    assert t.net == Decimal("20.00")
    assert t.gross == t.net + t.tax


def test_numbering_roundtrip():
    n = format_number("INV", 2026, 7)
    assert parse_number(n) == ("INV", 2026, 7)
    assert next_number(n) == "INV-2026-000008"


def test_bad_number_rejected():
    with pytest.raises(ValueError):
        parse_number("not-an-invoice")


def test_credit_note_cannot_exceed_invoice():
    with pytest.raises(ValueError):
        credit_for("INV-2026-000001", Decimal("50.00"), "goodwill", Decimal("20.00"))


def test_credit_allocation_sums():
    shares = allocate_credit(Decimal("9.00"), [Decimal("10.00"), Decimal("20.00")])
    assert sum(shares) == Decimal("9.00")
