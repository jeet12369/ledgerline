import pytest
from ledgerline.db.connection import connect
from ledgerline.db.migrations import migrate
from ledgerline.db.repository import Transaction, TransactionRepository
from ledgerline.core.money import Money


def _setup_repo():
    # In‑memory SQLite DB
    conn = connect(":memory:")
    migrate(conn)

    # Insert a merchant (required foreign key for transactions)
    conn.execute(
        "INSERT INTO merchants VALUES ('m_test', 'TestCo', 'USD', 'standard', '2024-01-01')"
    )
    repo = TransactionRepository(conn)
    return repo


def test_export_settled_returns_all_settled_transactions():
    """
    A merchant with a mix of settled and non‑settled transactions should receive *all*
    settled rows from export_settled, regardless of pagination size.

    The bug filtered rows after applying LIMIT/OFFSET, causing the export to stop early
    when a page contained fewer than the requested number of rows (because some rows were
    filtered out). This test verifies that the export includes every settled transaction.
    """
    repo = _setup_repo()

    # Create 7 transactions, alternating status; 4 of them are settled.
    # Dates are increasing so ordering is deterministic.
    data = [
        ("txn_001", "authorized"),
        ("txn_002", "settled"),
        ("txn_003", "authorized"),
        ("txn_004", "settled"),
        ("txn_005", "settled"),
        ("txn_006", "authorized"),
        ("txn_007", "settled"),
    ]

    for i, (txn_id, status) in enumerate(data, start=1):
        created_at = f"2024-01-{i:02d}T10:00:00+00:00"
        settled_at = (
            f"2024-01-{i+1:02d}T10:00:00+00:00" if status == "settled" else None
        )
        txn = Transaction(
            id=txn_id,
            merchant_id="m_test",
            amount=Money(1000 + i, "USD"),
            status=status,
            created_at=created_at,
            settled_at=settled_at,
        )
        repo.add(txn)

    expected_settled = sum(1 for _, s in data if s == "settled")
    exported = repo.export_settled("m_test", page_size=2)

    # The export must contain exactly the settled transactions we inserted.
    assert len(exported) == expected_settled, (
        f"exported {len(exported)} settled rows, expected {expected_settled}"
    )
    # Additionally, ensure every exported transaction really has status 'settled'.
    for txn in exported:
        assert txn.status == "settled"
    # And that the set of IDs matches the settled ones we created.
    exported_ids = {txn.id for txn in exported}
    expected_ids = {txn_id for txn_id, status in data if status == "settled"}
    assert exported_ids == expected_ids, "Exported transaction IDs do not match expected settled IDs"
