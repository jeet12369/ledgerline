import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund, RefundError


def _make_lines(skus, amount_per_line):
    """Helper to build OrderLine objects with the same amount."""
    return [OrderLine(sku=sku, amount=Money.from_major(amount_per_line, "USD")) for sku in skus]


def test_allocate_sum_matches_requested_amount():
    """
    When a refund amount does not divide evenly across order lines,
    the allocation must still sum to the original amount.
    """
    amount = Money.from_major("10.00", "USD")  # 1000 minor units
    lines = _make_lines(["A", "B", "C"], "5.00")
    shares = allocate(amount, lines)

    # The total of the allocated shares must equal the requested amount.
    assert sum(s.minor for s in shares) == amount.minor

    # No constant tweak can satisfy this invariant: each share is derived from
    # the exact proportional calculation, so the sum must be conserved.
    # Additionally, each share should be within one minor unit of the exact
    # proportional value.
    for line, share in zip(lines, shares):
        exact = (Decimal(line.amount.minor) * Decimal(amount.minor) /
                 Decimal(sum(l.amount.minor for l in lines)))
        assert abs(share.minor - int(exact.quantize(Decimal('1'), rounding=ROUND_HALF_UP))) <= 1


def test_refund_returns_allocated_total_equals_requested():
    """
    The refund API must report a total that matches the amount the customer
    is credited with. The allocated_total field should be exactly the requested
    refund amount, not off by a penny due to rounding.
    """
    amount = Money.from_major("10.00", "USD")
    lines = _make_lines(["A", "B", "C"], "5.00")
    result = refund(amount, lines)

    # The API should return the exact amount requested.
    assert result["requested"] == amount
    assert result["allocated_total"] == amount

    # The per‑line allocation must still sum to the requested amount.
    assert sum(s.minor for s in result["allocated"]) == amount.minor

    # Ensure that a refund that would exceed the order total is rejected.
    with pytest.raises(RefundError):
        refund(Money.from_major("16.00", "USD"), lines)
