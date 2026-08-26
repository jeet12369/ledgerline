"""Renewal decisions."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .periods import add_months


@dataclass(frozen=True)
class Subscription:
    id: str
    anchor: date
    months: int
    amount: Decimal
    cancelled_on: date | None = None

    def renews_on(self) -> date:
        return add_months(self.anchor, self.months)

    def is_active_on(self, day: date) -> bool:
        """Active up to but NOT including the cancellation day.

        A subscription cancelled on the renewal date must not renew — treating the boundary as
        inclusive bills a customer who cancelled in time, which is the complaint that reaches a
        regulator rather than a support queue.
        """
        if self.cancelled_on is not None and day >= self.cancelled_on:
            return False
        return self.anchor <= day < self.renews_on()
