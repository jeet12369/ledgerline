"""Credit notes — the negative counterpart of an invoice."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.rounding import allocate, to_cents


@dataclass(frozen=True)
class CreditNote:
    against: str
    amount: Decimal
    reason: str


def credit_for(invoice_number: str, amount: Decimal, reason: str, invoice_gross: Decimal) -> CreditNote:
    """A credit note may not exceed the invoice it credits.

    Over-crediting creates a negative receivable that reconciliation cannot explain, and in most
    jurisdictions misstates output tax for the period.
    """
    amount = to_cents(amount)
    if amount <= 0:
        raise ValueError("a credit note must be for a positive amount")
    if amount > to_cents(invoice_gross):
        raise ValueError("a credit note cannot exceed the invoice total")
    return CreditNote(against=invoice_number, amount=amount, reason=reason)


def allocate_credit(amount: Decimal, line_values: list) -> list:
    """Spread a credit across the lines it relates to, preserving the total exactly."""
    return allocate(amount, [int(Decimal(v) * 100) for v in line_values])
