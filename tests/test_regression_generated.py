import sqlite3
from datetime import datetime, timezone

import pytest

from ledgerline.db.repository import TransactionRepository, Transaction
from ledgerline.core.money import Money


@pytest.fixture
def repo():
    # In‑memory SQLite DB with the required schema
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE transactions (
            id TEXT PRIMARY KEY,
            merchant_id TEXT NOT NULL,
            amount_minor INTEGER NOT NULL,
            currency TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            settled_at TEXT
        )
        """
    )
    yield TransactionRepository(conn)
    conn.close()


def _add_txn(repo: TransactionRepository, *, txn_id: str, merchant_id: str, status: str, created_at: str):
    repo.add(
        Transaction(
            id=txn_id,
            merchant_id=merchant_id,
            amount=Money(100, "USD"),
            status=status,
            created_at=created_at,
            settled_at=created_at if status == "settled" else None,
        )
    )


def test_export_settled_returns_all_settled_transactions(repo):
    # 7 settled transactions for merchant "m1"
    timestamps = [
        "2023-01-01T10:00:00Z",
        "2023-01-01T10:00:01Z",
        "2023-01-01T10:00:02Z",
        "2023-01-01T10:00:03Z",
        "2023-01-01T10:00:04Z",
        "2023-01-01T10:00:05Z",
        "2023-01-01T10:00:06Z",
    ]
    for i, ts in enumerate(timestamps, start=1):
        _add_txn(
            repo,
            txn_id=f"t{i}",
            merchant_id="m1",
            status="settled",
            created_at=ts,
        )

    # Export with a page size smaller than the total count
    exported = repo.export_settled("m1", page_size=3)

    assert len(exported) == 7
    # Verify ordering is by created_at then id
    exported_ids = [t.id for t in exported]
    assert exported_ids == [f"t{i}" for i in range(1, 8)]


def test_export_settled_ignores_unsettled_transactions(repo):
    # Mix of settled and pending for the same merchant
    _add_txn(
        repo,
        txn_id="s1",
        merchant_id="m2",
        status="settled",
        created_at="2023-02-01T09:00:00Z",
    )
    _add_txn(
        repo,
        txn_id="p1",
        merchant_id="m2",
        status="pending",
        created_at="2023-02-01T09:01:00Z",
    )
    _add_txn(
        repo,
        txn_id="s2",
        merchant_id="m2",
        status="settled",
        created_at="2023-02-01T09:02:00Z",
    )

    exported = repo.export_settled("m2", page_size=2)

    assert len(exported) == 2
    exported_ids = {t.id for t in exported}
    assert exported_ids == {"s1", "s2"}


def test_export_settled_handles_duplicate_created_at(repo):
    # Three settled rows share the same timestamp but have different ids
    ts = "2023-03-15T12:00:00Z"
    for suffix in ("a", "b", "c"):
        _add_txn(
            repo,
            txn_id=f"dup-{suffix}",
            merchant_id="m3",
            status="settled",
            created_at=ts,
        )
    # Add a later transaction to ensure ordering after the duplicates
    _add_txn(
        repo,
        txn_id="later",
        merchant_id="m3",
        status="settled",
        created_at="2023-03-15T12:01:00Z",
    )

    exported = repo.export_settled("m3", page_size=2)

    assert len(exported) == 4
    # The first three should be the duplicates ordered by id (a, b, c)
    assert [t.id for t in exported[:3]] == ["dup-a", "dup-b", "dup-c"]
    assert exported[3].id == "later"


def test_transaction_from_row_is_idempotent(repo):
    # Insert a single transaction and fetch its row
    _add_txn(
        repo,
        txn_id="idemp",
        merchant_id="mid",
        status="settled",
        created_at="2023-04-01T00:00:00Z",
    )
    row = repo.conn.execute("SELECT * FROM transactions WHERE id = ?", ("idemp",)).fetchone()
    # Verify that calling from_row repeatedly yields equal Transaction objects
    for _ in range(5):
        txn1 = Transaction.from_row(row)
        txn2 = Transaction.from_row(row)
        assert txn1 == txn2
        # Also ensure the object is immutable (frozen dataclass)
        with pytest.raises(AttributeError):
            txn1.id = "changed"
