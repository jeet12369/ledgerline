"""Monthly fee waiver threshold."""
from decimal import Decimal

from ledgerline.fees.waiver import monthly_fee, qualifies_for_waiver


def test_above_the_threshold_waives():
    assert qualifies_for_waiver(Decimal("600.00"))
    assert monthly_fee(Decimal("600.00")) == Decimal("0.00")


def test_below_the_threshold_charges():
    assert not qualifies_for_waiver(Decimal("100.00"))
    assert monthly_fee(Decimal("100.00")) == Decimal("9.99")
