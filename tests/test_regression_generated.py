import pytest
from ledgerline.payments.refunds import allocate, refund, OrderLine, RefundError
from ledgerline.core.money import Money


def test_allocate_rounding_discrepancy():
    # Three equal lines, refund amount smaller than total, forces rounding adjustment.
    lines = [
        OrderLine("a", Money(1, "USD")),
        OrderLine("b", Money(1, "USD")),
        OrderLine("c", Money(1, "USD")),
    ]
    amount = Money(1, "USD")
    shares = allocate(amount, lines)

    # The sum of the allocated shares must equal the requested amount.
    assert sum(s.minor for s in shares) == amount.minor
    # Exactly one line should receive the cent; the others get zero.
    assert sorted(s.minor for s in shares) == [0, 0, 1]


def test_refund_over_refund_error():
    lines = [
        OrderLine("a", Money(500, "USD")),
        OrderLine("b", Money(500, "USD")),
    ]
    amount = Money(1000, "USD")

    # First refund consumes the whole order total.
    result = refund(amount, lines)
    assert result["allocated_total"] == amount

    # Any further refund should raise an error.
    with pytest.raises(RefundError):
        refund(amount, lines, already_refunded=amount)


def test_allocate_empty_lines_error():
    with pytest.raises(RefundError):
        allocate(Money(100, "USD"), [])


def test_allocate_invariant_sum():
    # Various line configurations and amounts; the allocated total must always match the request.
    line_sets = [
        [OrderLine("a", Money(100, "USD")), OrderLine("b", Money(200, "USD"))],
        [OrderLine("a", Money(33, "USD")), OrderLine("b", Money(67, "USD"))],
        [OrderLine("a", Money(1, "USD")), OrderLine("b", Money(2, "USD")), OrderLine("c", Money(3, "USD"))],
    ]
    amounts = [Money(0, "USD"), Money(50, "USD"), Money(99, "USD")]

    for lines in line_sets:
        order_total_minor = sum(ln.amount.minor for ln in lines)
        for amt in amounts:
            if amt.minor > order_total_minor:
                continue  # skip impossible refunds
            shares = allocate(amt, lines)
            assert sum(s.minor for s in shares) == amt.minor
