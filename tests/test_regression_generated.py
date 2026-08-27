import pytest
from decimal import Decimal

from ledgerline.core import rounding as r


def test_split_evenly_three_parts():
    amount = Decimal("10.00")
    parts = 3
    shares = r.split_evenly(amount, parts)
    # Expected: two shares of 3.33 and one of 3.34 (last absorbs residual)
    assert shares == [Decimal("3.33"), Decimal("3.33"), Decimal("3.34")]
    assert sum(shares) == r.to_cents(amount)


def test_split_evenly_one_cent_two_parts():
    amount = Decimal("0.01")
    parts = 2
    shares = r.split_evenly(amount, parts)
    # First part should be 0.00, second the residual 0.01
    assert shares == [Decimal("0.00"), Decimal("0.01")]
    assert sum(shares) == r.to_cents(amount)


def test_split_evenly_invalid_parts():
    with pytest.raises(ValueError):
        r.split_evenly(Decimal("5.00"), 0)


def test_allocate_three_equal_weights():
    amount = Decimal("10.00")
    weights = [1, 1, 1]
    shares = r.allocate(amount, weights)
    # Two shares should be 3.33, one (the first due to ordering) 3.34
    assert shares == [Decimal("3.34"), Decimal("3.33"), Decimal("3.33")]
    assert sum(shares) == r.to_cents(amount)


def test_allocate_invariant_sum_and_non_negative():
    test_cases = [
        (Decimal("0.00"), []),
        (Decimal("0.00"), [0, 0, 0]),
        (Decimal("5.00"), [1, 2, 3]),
        (Decimal("7.89"), [10, 20, 30, 40]),
        (Decimal("100.00"), [5, 0, 5]),
        (Decimal("0.03"), [1, 1]),
    ]
    for amount, weights in test_cases:
        shares = r.allocate(amount, weights)
        # Sum of allocated shares must equal the rounded amount
        assert sum(shares) == r.to_cents(amount)
        # No share should be negative
        for s in shares:
            assert s >= Decimal("0.00")
        # Each share must not exceed the total amount
        for s in shares:
            assert s <= r.to_cents(amount)
