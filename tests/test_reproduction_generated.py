import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund, RefundError


def _make_lines(count: int, per_line: str) -> list[OrderLine]:
    """Helper to create `count` OrderLine objects each with the same amount."""
    return [
        OrderLine(sku=f"SKU-{i}", amount=Money.from_major(per_line, "USD"))
        for i in range(count)
    ]


def test_allocate_rounding_preserves_requested_total():
    """
    When the refund amount does not divide evenly across order lines,
    the allocation must still sum to the original amount.

    The buggy implementation rounded each share independently,
    losing the remainder (e.g. 10.00 → 3×3.33 = 9.99).
    """
    lines = _make_lines(3, "5.00")  # three items, each $5.00
    amount = Money.from_major("10.00", "USD")  # $10.00 refund

    shares = allocate(amount, lines)

    # The allocated total must equal the requested amount.
    allocated_total = Money(sum(s.minor for s in shares), amount.currency)
    assert allocated_total == amount, (
        f"Allocated total {allocated_total} does not match requested {amount}"
    )

    # No line should differ from another by more than one minor unit
    # (the only way to distribute the rounding remainder fairly).
    minors = [s.minor for s in shares]
    assert max(minors) - min(minors) <= 1, "Allocation distribution is not balanced"


def test_refund_returns_allocated_total_equal_to_requested():
    """
    The `refund` helper should report an `allocated_total` that matches the
    requested refund amount, even when rounding is required.
    """
    lines = _make_lines(3, "5.00")
    amount = Money.from_major("10.00", "USD")

    result = refund(amount, lines)

    assert result["allocated_total"] == amount, (
        f"refund allocated_total {result['allocated_total']} != requested {amount}"
    )
    # Also ensure the per‑line shares still sum to the requested amount.
    shares_total = Money(sum(s.minor for s in result["allocated"]), amount.currency)
    assert shares_total == amount, "Sum of allocated shares does not equal requested amount"


def test_refund_raises_when_over_refunding():
    """
    If the cumulative refunded amount would exceed the order total,
    a RefundError must be raised.
    """
    lines = _make_lines(2, "5.00")  # order total $10.00
    already = Money.from_major("9.00", "USD")
    # Requesting $2.00 more would exceed the $10.00 order total.
    with pytest.raises(RefundError):
        refund(Money.from_major("2.00", "USD"), lines, already_refunded=already)
