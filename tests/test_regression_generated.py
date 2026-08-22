import sqlite3
from datetime import datetime, timezone, timedelta

import pytest

from ledgerline.db.repository import Transaction, TransactionRepository
from ledgerline.core.money import Money


@pytest.fixture
def conn():
    # In‑memory SQLite with the schema expected by the repository
    c = sqlite3.connect(":memory:")
    c.row_factory = sqlite3.Row
    c.execute(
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
    c.commit()
    yield c
    c.close()


def make_txn(
    txn_id: str,
    merchant_id: str,
    amount_minor: int,
    currency: str,
    status: str,
    created_at: datetime,
    settled_at: datetime | None = None,
) -> Transaction:
    return Transaction(
        id=txn_id,
        merchant_id=merchant_id,
        amount=Money(amount_minor, currency),
        status=status,
        created_at=created_at.isoformat(),
        settled_at=settled_at.isoformat() if settled_at else None,
    )


def insert_transactions(repo: TransactionRepository, txns):
    for txn in txns:
        repo.add(txn)


def test_export_settled_handles_one_extra_page(conn):
    """
    Regression test for the bug where a short page caused the export to stop early.
    We create 55 settled transactions (page size is 50 by default) and verify that
    all 55 are returned.
    """
    repo = TransactionRepository(conn)

    base_time = datetime(2023, 1, 1, tzinfo=timezone.utc)
    settled = [
        make_txn(
            txn_id=f"settled-{i}",
            merchant_id="M1",
            amount_minor=100 + i,
            currency="USD",
            status="settled",
            created_at=base_time + timedelta(seconds=i),
            settled_at=base_time + timedelta(seconds=i, minutes=1),
        )
        for i in range(55)
    ]

    insert_transactions(repo, settled)

    exported = repo.export_settled("M1")
    assert len(exported) == 55
    # Ensure ordering is oldest first (by created_at then id)
    assert [t.id for t in exported] == [f"settled-{i}" for i in range(55)]


def test_export_settled_ignores_unsettled_and_pages_correctly(conn):
    """
    Ensure that unsettled transactions are ignored and that paging works with a
    custom page size that forces multiple pages.
    """
    repo = TransactionRepository(conn)

    base_time = datetime(2023, 2, 1, tzinfo=timezone.utc)

    # 30 settled, 20 unsettled, then another 30 settled
    settled_first = [
        make_txn(
            txn_id=f"s1-{i}",
            merchant_id="M2",
            amount_minor=200 + i,
            currency="EUR",
            status="settled",
            created_at=base_time + timedelta(seconds=i),
            settled_at=base_time + timedelta(seconds=i, minutes=1),
        )
        for i in range(30)
    ]

    unsettled = [
        make_txn(
            txn_id=f"u-{i}",
            merchant_id="M2",
            amount_minor=300 + i,
            currency="EUR",
            status="pending",
            created_at=base_time + timedelta(seconds=30 + i),
        )
        for i in range(20)
    ]

    settled_second = [
        make_txn(
            txn_id=f"s2-{i}",
            merchant_id="M2",
            amount_minor=400 + i,
            currency="EUR",
            status="settled",
            created_at=base_time + timedelta(seconds=50 + i),
            settled_at=base_time + timedelta(seconds=50 + i, minutes=1),
        )
        for i in range(30)
    ]

    insert_transactions(repo, settled_first + unsettled + settled_second)

    # Use a page size that does not divide the total settled count (60)
    exported = repo.export_settled("M2", page_size=25)

    assert len(exported) == 60
    # Verify that only settled ids appear and in the correct order
    expected_ids = [f"s1-{i}" for i in range(30)] + [f"s2-{i}" for i in range(30)]
    assert [t.id for t in exported] == expected_ids
    # Ensure no unsettled transaction leaked into the result
    assert all(t.status == "settled" for t in exported)
