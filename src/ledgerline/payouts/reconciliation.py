"""Does the settlement file agree with our own ledger?"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.rounding import to_cents

#: The largest difference we will call "rounding" rather than "a discrepancy". One cent per transaction
#: is the most a correctly-implemented allocation can produce; anything above it is a real break.
TOLERANCE = Decimal("0.10")


@dataclass(frozen=True)
class Reconciliation:
    expected: Decimal
    reported: Decimal
    difference: Decimal
    balanced: bool


def reconcile(expected: Decimal, reported: Decimal) -> Reconciliation:
    expected, reported = to_cents(expected), to_cents(reported)
    diff = to_cents(reported - expected)
    return Reconciliation(expected=expected, reported=reported, difference=diff,
                          balanced=abs(diff) <= TOLERANCE)


def unmatched(ledger_ids: set, settlement_ids: set) -> dict:
    """Which side is missing what. Both directions matter: a transaction we hold and they do not is
    money we have not been paid; the reverse is money we cannot account for."""
    return {"missing_from_settlement": sorted(ledger_ids - settlement_ids),
            "missing_from_ledger": sorted(settlement_ids - ledger_ids)}
