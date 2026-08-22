import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund


def test_allocate_shares_sum_to_requested_amount():
    # Three order lines each 5.00 USD, refunding 10.00 USD across them.
    lines = [OrderLine(f"SKU-{c}", Money.from_major("5.00", "USD")) for c in "ABC"]
    amount = Money.from_major("10.00", "USD")
    shares = allocate(amount, lines)

    # The sum of the allocated shares must equal the requested refund amount.
    total_allocated_minor = sum(s.minor for s in shares)
    assert total_allocated_minor == amount.minor, (
        f"Allocated total {total_allocated_minor} minor does not match requested "
        f"{amount.minor} minor"
    )


def test_refund_allocated_total_matches_requested():
    # Same scenario as above, but using the high‑level refund API.
    lines = [OrderLine(f"SKU-{c}", Money.from_major("5.00", "USD")) for c in "ABC"]
    amount = Money.from_major("10.00", "USD")
    result = refund(amount, lines)

    allocated_total = result["allocated_total"]
    # The total reported by the refund operation must equal the amount requested.
    assert allocated_total.minor == amount.minor, (
        f"Refund allocated total {allocated_total.minor} minor does not match requested "
        f"{amount.minor} minor"
    )
