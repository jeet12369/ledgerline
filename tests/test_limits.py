"""Velocity limits."""
from datetime import datetime, timedelta
from decimal import Decimal

from ledgerline.limits.velocity import Limit, exceeds, within_window

NOW = datetime(2026, 6, 1, 12, 0, 0)


def _ev(hours_ago, amount):
    return {"at": NOW - timedelta(hours=hours_ago), "amount": Decimal(amount)}


def test_window_includes_its_far_edge():
    assert len(within_window([_ev(24, "10.00")], NOW, 24)) == 1


def test_window_excludes_older_events():
    assert within_window([_ev(25, "10.00")], NOW, 24) == []


def test_amount_limit():
    lim = Limit(24, Decimal("100.00"), 10)
    assert exceeds([_ev(1, "95.00")], NOW, lim, Decimal("10.00"))
    assert not exceeds([_ev(1, "50.00")], NOW, lim, Decimal("10.00"))


def test_count_limit():
    lim = Limit(24, Decimal("1000.00"), 2)
    assert exceeds([_ev(1, "1.00"), _ev(2, "1.00")], NOW, lim, Decimal("1.00"))
