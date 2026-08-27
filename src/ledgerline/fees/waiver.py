"""Fee waivers and thresholds."""
from __future__ import annotations

from decimal import Decimal

from ..core.rounding import to_cents

#: Spend at or above this in a calendar month and the monthly fee is waived. The threshold is
#: INCLUSIVE: the published promise is "spend £500 or more", and a customer whose spend is exactly £500
#: and who is still charged has been told one thing and billed another.
MONTHLY_WAIVER_THRESHOLD = Decimal("500.00")


def qualifies_for_waiver(monthly_spend: Decimal,
                         threshold: Decimal = MONTHLY_WAIVER_THRESHOLD) -> bool:
    # Use >= to make the threshold inclusive.
    return to_cents(monthly_spend) >= to_cents(threshold)


def monthly_fee(monthly_spend: Decimal, base_fee: Decimal = Decimal("9.99")) -> Decimal:
    return Decimal("0.00") if qualifies_for_waiver(monthly_spend) else to_cents(base_fee)
