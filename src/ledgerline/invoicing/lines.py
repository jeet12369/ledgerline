"""Invoice lines."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.rounding import to_cents


@dataclass(frozen=True)
class Line:
    description: str
    quantity: int
    unit_price: Decimal
    category: str = "standard"
    discount: Decimal = Decimal("0.00")

    def subtotal(self) -> Decimal:
        """Quantity x unit price, before discount and tax."""
        if self.quantity < 0:
            raise ValueError("quantity cannot be negative")
        return to_cents(Decimal(self.unit_price) * self.quantity)

    def net(self) -> Decimal:
        """What this line contributes to the taxable base."""
        return to_cents(self.subtotal() - Decimal(self.discount))
