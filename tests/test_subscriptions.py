"""Billing periods, proration and renewals."""
from datetime import date
from decimal import Decimal

from ledgerline.subscriptions.periods import add_months, days_in_period, period_for
from ledgerline.subscriptions.proration import credit_unused, prorate
from ledgerline.subscriptions.renewals import Subscription


def test_month_end_is_clamped():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)


def test_ordinary_month_addition():
    assert add_months(date(2026, 3, 15), 2) == date(2026, 5, 15)


def test_periods_are_half_open():
    start, end = period_for(date(2026, 3, 1))
    assert start == date(2026, 3, 1) and end == date(2026, 4, 1)
    assert days_in_period(start, end) == 31


def test_proration_is_a_share_of_the_period():
    amount = prorate(Decimal("31.00"), date(2026, 3, 1), date(2026, 4, 1), date(2026, 3, 21))
    assert amount == Decimal("11.00")


def test_full_period_prorates_to_the_whole():
    assert prorate(Decimal("30.00"), date(2026, 4, 1), date(2026, 5, 1),
                   date(2026, 4, 1)) == Decimal("30.00")


def test_credit_for_unused_time():
    assert credit_unused(Decimal("30.00"), date(2026, 4, 1), date(2026, 5, 1),
                         date(2026, 4, 16)) == Decimal("15.00")


def test_cancelled_on_the_day_does_not_renew():
    s = Subscription("s1", date(2026, 1, 1), 1, Decimal("10.00"), cancelled_on=date(2026, 1, 15))
    assert not s.is_active_on(date(2026, 1, 15))
    assert s.is_active_on(date(2026, 1, 14))
