import pytest
from decimal import Decimal

from ledgerline.payouts.reconciliation import reconcile, unmatched, TOLERANCE


def test_reconcile_balanced_within_tolerance():
    # Difference exactly at the tolerance limit should be considered balanced
    expected = Decimal("100.00")
    reported = expected + TOLERANCE  # 0.01 difference
    result = reconcile(expected, reported)
    assert result.difference == TOLERANCE
    assert result.balanced is True


def test_reconcile_unbalanced_exceeds_tolerance():
    # Difference just above the tolerance should be flagged as unbalanced
    expected = Decimal("200.00")
    reported = expected + TOLERANCE + Decimal("0.01")  # 0.02 difference
    result = reconcile(expected, reported)
    assert result.difference == Decimal("0.02")
    assert result.balanced is False


def test_unmatched_returns_correct_missing_sets():
    ledger_ids = {"a", "b", "c", "d"}
    settlement_ids = {"c", "d", "e"}
    missing = unmatched(ledger_ids, settlement_ids)
    assert missing == {
        "missing_from_settlement": ["a", "b"],  # ledger has these, settlement lacks them
        "missing_from_ledger": ["e"],           # settlement has this, ledger lacks it
    }


def test_reconcile_balanced_flag_matches_tolerance_logic():
    # Invariant: the balanced flag must reflect whether the absolute difference is within tolerance
    test_cases = [
        (Decimal("10.00"), Decimal("10.00")),                     # diff 0.00
        (Decimal("15.00"), Decimal("15.01")),                     # diff 0.01 (tolerance)
        (Decimal("20.00"), Decimal("20.02")),                     # diff 0.02 (exceeds)
        (Decimal("0.00"), Decimal("-0.01")),                      # diff -0.01 (tolerance)
        (Decimal("-5.00"), Decimal("-5.03")),                     # diff -0.03 (exceeds)
    ]
    for expected, reported in test_cases:
        rec = reconcile(expected, reported)
        assert (abs(rec.difference) <= TOLERANCE) == rec.balanced
        # also ensure difference is correctly rounded to cents
        assert rec.difference == (rec.reported - rec.expected)  # both already to cents
