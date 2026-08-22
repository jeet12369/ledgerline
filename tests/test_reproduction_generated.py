import pytest

from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund


def test_allocate_sum_matches_requested_amount():
    """
    The allocated per‑line refund amounts must sum exactly to the total refund amount.
    The current buggy implementation loses a penny when the amount does not divide
    evenly across the order lines (e.g. $10.00 across three $5.00 lines yields $9.99).
    """
    lines = [OrderLine(f"SKU-{c}", Money.from_major("5.00", "USD")) for c in "ABC"]
    amount = Money.from_major("10.00", "USD")
    shares = allocate(amount, lines)

    # Invariant: the sum of the allocated minor units equals the requested amount's minor units.
    allocated_minor_sum = sum(share.minor for share in shares)
    assert allocated_minor_sum == amount.minor, (
        f"Allocated total {allocated_minor_sum} minor units does not match requested "
        f"{amount.minor} minor units"
    )


def test_refund_allocated_total_equals_requested():
    """
    The refund API should report an allocated_total that matches the requested refund amount.
    A bug in the allocation logic caused the reported total to be one cent short.
    """
    lines = [OrderLine(f"SKU-{c}", Money.from_major("5.00", "USD")) for c in "ABC"]
    amount = Money.from_major("10.00", "USD")
    result = refund(amount, lines)

    allocated_total = result["allocated_total"]
    # Invariant: the allocated_total Money object must be equal to the requested amount.
    assert allocated_total == amount, (
        f"Refund allocated_total {allocated_total} does not equal the requested amount {amount}"
    )
    # Also ensure the per‑line allocation list length matches the input lines.
    assert len(result["allocated"]) == len(lines), (
        "Number of allocated shares does not match number of order lines"
    )
