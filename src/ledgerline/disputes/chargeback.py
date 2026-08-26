"""Chargeback lifecycle and the deadlines that govern it."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from ..core.rounding import to_cents

#: Card-scheme response windows, in calendar days from notification.
RESPOND_BY_DAYS = {"visa": 30, "mastercard": 45, "amex": 20}


@dataclass(frozen=True)
class Chargeback:
    payment_id: str
    amount: Decimal
    scheme: str
    opened_on: date

    def respond_by(self) -> date:
        """The last day evidence can be submitted.

        Inclusive of the final day: a 30-day window opened on the 1st closes on the 31st. Treating it as
        exclusive silently forfeits a winnable dispute, and nothing in the system notices — the money is
        simply gone.
        """
        days = RESPOND_BY_DAYS.get(self.scheme)
        if days is None:
            raise ValueError(f"unknown scheme: {self.scheme}")
        return self.opened_on + timedelta(days=days)

    def can_respond_on(self, day: date) -> bool:
        return day <= self.respond_by()


def liability(amount: Decimal, representment_won: bool, scheme_fee: Decimal = Decimal("15.00")) -> Decimal:
    """What the merchant ends up out of pocket.

    Winning a representment returns the disputed amount but NOT the scheme's fee — a detail merchants
    query constantly, and getting it wrong overstates their recovery.
    """
    if representment_won:
        return to_cents(scheme_fee)
    return to_cents(Decimal(amount) + Decimal(scheme_fee))
