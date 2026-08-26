"""How much a customer may transact in a window."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal

from ..core.rounding import to_cents


@dataclass(frozen=True)
class Limit:
    window_hours: int
    max_amount: Decimal
    max_count: int


def within_window(events: list, now: datetime, hours: int) -> list:
    """Events inside the trailing window, boundary INCLUSIVE at the far edge.

    An exclusive boundary lets a transaction at exactly the window edge escape the limit, which is the
    behaviour a fraudster finds first.
    """
    cutoff = now - timedelta(hours=hours)
    return [e for e in events if e["at"] >= cutoff]


def exceeds(events: list, now: datetime, limit: Limit, amount: Decimal) -> bool:
    recent = within_window(events, now, limit.window_hours)
    spent = sum(Decimal(e["amount"]) for e in recent)
    if len(recent) + 1 > limit.max_count:
        return True
    return to_cents(spent + Decimal(amount)) > to_cents(limit.max_amount)
