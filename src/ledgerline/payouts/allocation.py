"""Splitting a payout across the transactions that make it up."""
from __future__ import annotations

from decimal import Decimal

from ..core.rounding import allocate, to_cents


def net_payout(gross: Decimal, fees: Decimal, refunds: Decimal, reserve: Decimal = Decimal("0.00")) -> Decimal:
    """What actually reaches the merchant's bank."""
    amount = Decimal(gross) - Decimal(fees) - Decimal(refunds) - Decimal(reserve)
    return to_cents(amount)


def split_across_transactions(payout: Decimal, transaction_values: list) -> list:
    """Attribute a payout back to its transactions so the statement reconciles.

    The parts must sum to the payout exactly. A merchant reconciling a settlement file against their own
    order book treats a one-cent difference as a missing transaction, not as rounding.
    """
    return allocate(payout, [int(Decimal(v) * 100) for v in transaction_values])
