import pytest
from decimal import Decimal

from ledgerline.tax import rates


def test_french_reduced_rate_is_correct():
    # The French reduced VAT rate should be 5.5%, not 5%
    assert rates.rate_for("FR", "reduced") == Decimal("0.055")


def test_unknown_rate_raises():
    with pytest.raises(rates.UnknownRate):
        rates.rate_for("XX", "standard")


def test_is_zero_rated_true_and_false():
    assert rates.is_zero_rated("GB", "zero") is True
    assert rates.is_zero_rated("GB", "standard") is False


def test_rate_for_matches_internal_mapping():
    for (jurisdiction, category), expected_rate in rates.RATES.items():
        assert rates.rate_for(jurisdiction, category) == expected_rate


def test_all_rates_are_between_0_and_1():
    for rate in rates.RATES.values():
        assert Decimal("0") <= rate <= Decimal("1")
