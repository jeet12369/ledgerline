"""Money rounding — the single quantization point."""
from decimal import Decimal

from ledgerline.core.rounding import allocate, split_evenly, to_cents, truncate_to_cents


def test_cents_rounds_half_up():
    assert to_cents(Decimal("1.005")) == Decimal("1.01")
    assert to_cents(Decimal("2.344")) == Decimal("2.34")


def test_truncate_never_rounds_up():
    assert truncate_to_cents(Decimal("1.009")) == Decimal("1.00")


def test_split_evenly_sums_to_the_whole():
    parts = split_evenly(Decimal("10.00"), 3)
    assert sum(parts) == Decimal("10.00")
    assert len(parts) == 3


def test_allocation_sums_to_the_whole():
    shares = allocate(Decimal("10.00"), [1, 1, 1])
    assert sum(shares) == Decimal("10.00")


def test_allocation_is_weighted():
    shares = allocate(Decimal("30.00"), [1, 2])
    assert shares[1] > shares[0]
    assert sum(shares) == Decimal("30.00")


def test_allocation_with_no_weight_is_zero():
    assert allocate(Decimal("5.00"), [0, 0]) == [Decimal("0.00"), Decimal("0.00")]
