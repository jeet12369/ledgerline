import pytest
from decimal import Decimal

from ledgerline.payouts.reconciliation import reconcile


def test_reconcile_flags_breaks_above_one_penny():
    """
    A payout that is 8 pence (0.08) short of the ledger amount should be considered
    unbalanced. Historically only a difference of 0.01 (one penny) is tolerated.
    """
    r = reconcile(Decimal("100.00"), Decimal("99.92"))  # 0.08 short
    assert not r.balanced, "Differences greater than one penny must not be marked balanced"
    assert r.difference == Decimal("-0.08")
    # Ensure the sign of the difference reflects the shortfall
    assert r.difference < Decimal("0")
