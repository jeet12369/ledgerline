import pytest
from datetime import datetime, timezone

from ledgerline.reporting.periods import month_period
from ledgerline.reporting.statements import build_statement
from ledgerline.core.money import Money


def test_month_period_excludes_next_month_day():
    """
    For months that have 30 days (e.g., April 2024), the period should NOT contain
    any datetime that falls on the first day of the following month.
    """
    period = month_period(2024, 4)  # April 2024 has 30 days
    next_month_day = datetime(2024, 5, 1, 12, 0, tzinfo=timezone.utc)
    assert not period.contains(next_month_day), (
        "April period incorrectly includes May 1st, causing overlap with the May statement."
    )


def test_build_statement_excludes_transactions_outside_period():
    """
    A transaction whose creation date is on the first day of the month following the
    statement period must not appear in the statement lines.
    """
    # February 2024 period (should cover only Feb 1‑Feb 29)
    period = month_period(2024, 2)

    # Transaction created on March 1st should be excluded
    class DummyTx:
        id = "tx1"
        amount = Money.zero("USD")
        created_at = "2024-03-01T00:00:00"
        settled_at = "2024-03-02T00:00:00"

    statement = build_statement("merchant_123", period, [DummyTx()])
    assert len(statement.lines) == 0, (
        "Transaction on March 1st was incorrectly included in the February statement."
    )
