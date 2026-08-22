import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund


def _make_lines(sku_prefix: str, per_line_major: str, count: int, currency: str = "USD") -> list[OrderLine]:
    """Helper to create a list of OrderLine objects with equal amounts."""
    return [
        OrderLine(f"{sku_prefix}{i}", Money.from_major(per_line_major, currency))
        for i in range(count)
    ]


def test_allocate_preserves_requested_total():
    """
    The allocation of a refund amount across order lines must preserve the total amount.
    For a $10.00 refund across three $5.00 lines the sum of the allocated shares
    should equal the requested $10.00, not $9.99.
    """
    amount = Money.from_major("10.00", "USD")
    lines = _make_lines("SKU-", "5.00", 3, "USD")
    shares = allocate(amount, lines)

    # Invariant: the sum of allocated minors must equal the requested amount minor.
    allocated_total_minor = sum(share.minor for share in shares)
    assert allocated_total_minor == amount.minor, (
        f"Allocated total {allocated_total_minor} does not match requested {amount.minor}"
    )

    # Sanity check: each share should be a non‑negative integer amount.
    for share in shares:
        assert isinstance(share.minor, int) and share.minor >= 0


def test_refund_returns_total_matching_requested():
    """
    The refund() helper should report an allocated_total that matches the requested amount.
    The current buggy implementation returns $9.99 for a $10.00 refund, which this test
    will catch.
    """
    amount = Money.from_major("10.00", "USD")
    lines = _make_lines("SKU-", "5.00", 3, "USD")
    result = refund(amount, lines)

    # The allocated_total in the result must equal the requested amount.
    allocated_total = result["allocated_total"]
    assert allocated_total == amount, (
        f"Refund allocated_total {allocated_total} does not equal requested {amount}"
    )

    # The allocated list must sum to the same total.
    allocated_sum = Money(sum(s.minor for s in result["allocated"]), amount.currency)
    assert allocated_sum == allocated_total, (
        f"Sum of allocated shares {allocated_sum} does not equal allocated_total {allocated_total}"
    )
