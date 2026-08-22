import pytest
from datetime import datetime, timezone

from ledgerline.db.connection import connect
from ledgerline.db.migrations import migrate
from ledgerline.db.repository import Transaction, TransactionRepository
from ledgerline.core.money import Money


def _setup_repo(transactions):
    """Create an in‑memory repo and insert the given Transaction objects."""
    conn = connect(":memory:")
    migrate(conn)
    # Minimal merchant row required by foreign‑key constraints
    conn.execute(
        "INSERT INTO merchants VALUES ('m_test','TestCo','USD','standard','2024-01-01')"
    )
    repo = TransactionRepository(conn)
    for txn in transactions:
        repo.add(txn)
    return repo


def _make_txn(idx: int, status: str) -> Transaction:
    """Helper to build a transaction with deterministic timestamps."""
    created = datetime(2024, 3, idx + 1, 10, 0, 0, tzinfo=timezone.utc).isoformat()
    settled = (
        datetime(2024, 3, idx + 2, 10, 0, 0, tzinfo=timezone.utc).isoformat()
        if status == "settled"
        else None
    )
    return Transaction(
        id=f"txn_{idx:03d}",
        merchant_id="m_test",
        amount=Money(1000 + idx, "USD"),
        status=status,
        created_at=created,
        settled_at=settled,
    )


def test_export_settled_all_transactions_are_returned():
    """
    When a merchant has *only* settled transactions the export must return every row.
    This is the baseline that already works in the buggy code.
    """
    txns = [_make_txn(i, "settled") for i in range(8)]
    repo = _setup_repo(txns)

    exported = repo.export_settled("m_test", page_size=5)

    assert len(exported) == 8
    # IDs should be in creation order
    assert [t.id for t in exported] == [f"txn_{i:03d}" for i in range(8)]
    # All exported rows must have status 'settled'
    assert all(t.status == "settled" for t in exported)


def test_export_settled_mixed_transactions_returns_all_settled():
    """
    A merchant with a mix of settled and non‑settled transactions must still receive
    *all* settled rows in the export. The current implementation stops early because
    pagination is applied before filtering on status.
    """
    # Create 10 transactions, alternating settled / authorized
    txns = [_make_txn(i, "settled" if i % 2 == 0 else "authorized") for i in range(10)]
    repo = _setup_repo(txns)

    exported = repo.export_settled("m_test", page_size=3)

    # There are 5 settled transactions (indices 0,2,4,6,8)
    assert len(exported) == 5
    expected_ids = [f"txn_{i:03d}" for i in range(10) if i % 2 == 0]
    assert [t.id for t in exported] == expected_ids
    assert all(t.status == "settled" for t in exported)
