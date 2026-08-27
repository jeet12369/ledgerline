import pytest
from decimal import Decimal

from ledgerline.core.rounding import allocate, truncate_to_cents


def test_allocate_residual_goes_to_largest_weight():
    """
    When an amount cannot be split evenly across weighted shares, the leftover cent
    should be allocated to the line with the largest fractional remainder (which
    corresponds to the largest weight in this simple case). The current buggy
    implementation always gives the residual to the last line.
    """
    amount = Decimal("10.00")
    # Weights that sum to 9, causing a 1‑cent residual after truncation.
    weights = [5, 3, 1]  # represent £5, £3, £1 line values

    shares = allocate(amount, weights)

    # Invariant: the shares must sum exactly to the original amount.
    assert sum(shares) == amount

    # Expected shares after correct largest‑remainder allocation:
    #   raw shares: 5.555..., 3.333..., 1.111...
    #   truncated: 5.55,   3.33,   1.11   → residual 0.01
    #   residual goes to the first (largest) share.
    expected = [Decimal("5.56"), Decimal("3.33"), Decimal("1.11")]
    assert shares == expected

    # Additional sanity check: the line that received the extra cent
    # must have the largest raw fractional part.
    raw_shares = [amount * Decimal(w) / Decimal(sum(weights)) for w in weights]
    fractions = [r - truncate_to_cents(r) for r in raw_shares]
    max_fraction_index = max(range(len(fractions)), key=lambda i: fractions[i])
    assert max_fraction_index == 0  # the first line has the largest remainder
    assert shares[max_fraction_index] == expected[max_fraction_index]
