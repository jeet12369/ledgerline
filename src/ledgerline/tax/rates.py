"""Statutory tax rates by jurisdiction and category."""
from __future__ import annotations

from decimal import Decimal

#: (jurisdiction, category) -> rate. A category is the tax treatment of a product, not the product.
RATES = {
    ("GB", "standard"): Decimal("0.20"),
    ("GB", "reduced"): Decimal("0.05"),
    ("GB", "zero"): Decimal("0.00"),
    ("DE", "standard"): Decimal("0.19"),
    ("DE", "reduced"): Decimal("0.07"),
    ("FR", "standard"): Decimal("0.20"),
    ("FR", "reduced"): Decimal("0.055"),
    ("IE", "standard"): Decimal("0.23"),
    ("US-CA", "standard"): Decimal("0.0725"),
    ("US-NY", "standard"): Decimal("0.08875"),
}


class UnknownRate(LookupError):
    """No statutory rate is on file for this jurisdiction and category.

    Raised rather than defaulted. A silent 0% is indistinguishable from a genuine zero-rating and ships
    an under-charged invoice; a silent 20% over-charges. Neither is recoverable after the fact.
    """


def rate_for(jurisdiction: str, category: str = "standard") -> Decimal:
    try:
        return RATES[(jurisdiction, category)]
    except KeyError:
        raise UnknownRate(f"no rate on file for {jurisdiction}/{category}") from None


def is_zero_rated(jurisdiction: str, category: str) -> bool:
    return rate_for(jurisdiction, category) == Decimal("0.00")
