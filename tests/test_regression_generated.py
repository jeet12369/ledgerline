import pytest
from ledgerline.core.money import Money
from ledgerline.payments.refunds import OrderLine, allocate, refund, RefundError


def test_allocate_rounding_sum_matches_requested():
    # Order total = $100.00 split across three lines
    lines = [
        OrderLine(sku="A", amount=Money(3333, "USD")),  # $33.33
        OrderLine(sku="B", amount=Money(3333, "USD")),  # $33.33
        OrderLine(sku="C", amount=Money(3334, "USD")),  # $33.34
    ]
    amount = Money(1000, "USD")  # $10.00 refund
    allocated = allocate(amount, lines)

    # The allocation list should be parallel to lines
    assert len(allocated) == len(lines)

    # The sum of allocated cents must equal the requested amount
    total_allocated = sum(m.minor for m in allocated)
    assert total_allocated == amount.minor


def test_refund_returns_correct_allocated_total():
    lines = [
        OrderLine(sku="X", amount=Money(5000, "USD")),  # $50.00
        OrderLine(sku="Y", amount=Money(5000, "USD")),  # $50.00
    ]
    amount = Money(2500, "USD")  # $25.00 refund
    result = refund(amount, lines)

    # The allocated_total reported by refund must equal the requested amount
    assert result["allocated_total"].minor == amount.minor
    # The allocated list must sum to the same total
    assert sum(m.minor for m in result["allocated"]) == amount.minor
    # The lines field should contain the SKUs in order
    assert result["lines"] == ["X", "Y"]


def test_allocate_invariant_sum_equals_amount_multiple_cases():
    # Various realistic line configurations and refund amounts
    test_cases = [
        (
            [
                OrderLine(sku="A", amount=Money(1200, "USD")),  # $12.00
                OrderLine(sku="B", amount=Money(8800, "USD")),  # $88.00
            ],
            Money(1000, "USD"),  # $10.00
        ),
        (
            [
                OrderLine(sku="A", amount=Money(2500, "USD")),  # $25.00
                OrderLine(sku="B", amount=Money(2500, "USD")),  # $25.00
                OrderLine(sku="C", amount=Money(5000, "USD")),  # $50.00
            ],
            Money(3333, "USD"),  # $33.33
        ),
        (
            [
                OrderLine(sku="A", amount=Money(1, "USD")),    # $0.01
                OrderLine(sku="B", amount=Money(9999, "USD")), # $99.99
            ],
            Money(1, "USD"),  # $0.01
        ),
        (
            [
                OrderLine(sku="A", amount=Money(1000, "USD")),  # $10.00
                OrderLine(sku="B", amount=Money(2000, "USD")),  # $20.00
                OrderLine(sku="C", amount=Money(3000, "USD")),  # $30.00
                OrderLine(sku="D", amount=Money(4000, "USD")),  # $40.00
            ],
            Money(0, "USD"),  # $0.00 (zero refund)
        ),
    ]

    for lines, amount in test_cases:
        allocated = allocate(amount, lines)
        assert sum(m.minor for m in allocated) == amount.minor
        assert len(allocated) == len(lines)
