import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund, RefundError


def _make_order_lines():
    """Create three order lines each worth 5.00 USD."""
    return [
        OrderLine(sku=f"SKU-{c}", amount=Money.from_major("5.00", "USD"))
        for c in "ABC"
    ]


def test_allocate_shares_sum_to_requested_amount():
    """The per‑line allocation must sum exactly to the requested refund amount."""
    amount = Money.from_major("10.00", "USD")
    lines = _make_order_lines()
    shares = allocate(amount, lines)

    # The total of the allocated shares should equal the original amount.
    total_allocated_minor = sum(s.minor for s in shares)
    assert total_allocated_minor == amount.minor, (
        f"Allocated shares sum to {total_allocated_minor} minor units, "
        f"expected {amount.minor}"
    )


def test_refund_returns_total_matching_requested_amount():
    """Refund should report an allocated_total that matches the requested amount."""
    amount = Money.from_major("10.00", "USD")
    lines = _make_order_lines()
    result = refund(amount, lines)

    # The allocated_total in the refund result must be equal to the requested amount.
    assert result["allocated_total"] == amount, (
        f"Refund allocated_total is {result['allocated_total']}, "
        f"expected {amount}"
    )
