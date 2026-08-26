"""Chargeback deadlines and liability."""
from datetime import date
from decimal import Decimal

import pytest

from ledgerline.disputes.chargeback import Chargeback, liability


def test_respond_by_is_inclusive_of_the_final_day():
    cb = Chargeback("p1", Decimal("50.00"), "visa", date(2026, 3, 1))
    assert cb.respond_by() == date(2026, 3, 31)
    assert cb.can_respond_on(date(2026, 3, 31))
    assert not cb.can_respond_on(date(2026, 4, 1))


def test_unknown_scheme_rejected():
    with pytest.raises(ValueError):
        Chargeback("p1", Decimal("50.00"), "discover", date(2026, 3, 1)).respond_by()


def test_losing_costs_the_amount_and_the_fee():
    assert liability(Decimal("50.00"), False) == Decimal("65.00")


def test_winning_still_costs_the_scheme_fee():
    assert liability(Decimal("50.00"), True) == Decimal("15.00")
