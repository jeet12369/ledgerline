"""Payout scheduling, allocation and reconciliation."""
from datetime import date
from decimal import Decimal

from ledgerline.payouts.allocation import net_payout, split_across_transactions
from ledgerline.payouts.reconciliation import reconcile, unmatched
from ledgerline.payouts.schedule import is_business_day, next_business_day, payout_date


def test_weekend_is_not_a_business_day():
    assert not is_business_day(date(2026, 8, 22))          # Saturday
    assert is_business_day(date(2026, 8, 21))              # Friday


def test_next_business_day_skips_the_weekend():
    assert next_business_day(date(2026, 8, 21)) == date(2026, 8, 24)


def test_payout_counts_business_days():
    # Friday capture, 2 business days -> Tuesday
    assert payout_date(date(2026, 8, 21), 2) == date(2026, 8, 25)


def test_net_payout_subtracts_everything():
    assert net_payout(Decimal("100.00"), Decimal("2.50"),
                      Decimal("10.00"), Decimal("1.00")) == Decimal("86.50")


def test_split_reconciles_to_the_payout():
    parts = split_across_transactions(Decimal("100.00"), [Decimal("30.00"), Decimal("70.00")])
    assert sum(parts) == Decimal("100.00")


def test_reconcile_balances_within_tolerance():
    r = reconcile(Decimal("100.00"), Decimal("100.01"))
    assert r.balanced


def test_reconcile_flags_a_real_break():
    r = reconcile(Decimal("100.00"), Decimal("95.00"))
    assert not r.balanced
    assert r.difference == Decimal("-5.00")


def test_unmatched_reports_both_directions():
    out = unmatched({"a", "b"}, {"b", "c"})
    assert out["missing_from_settlement"] == ["a"]
    assert out["missing_from_ledger"] == ["c"]
