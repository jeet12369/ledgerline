import pytest
from decimal import Decimal

from ledgerline.fx.rates import RateTable, convert, convert_all, RateUnavailable
from ledgerline.core.money import Money


def test_convert_missing_rate_raises():
    """
    When no USD→SEK rate is present, conversion must be rejected.
    The buggy implementation silently used a 1:1 rate, resulting in a
    tenth‑of‑the‑expected payout.
    """
    table = RateTable()  # empty table, no rates configured
    amount = Money.from_major("100.00", "USD")
    with pytest.raises(RateUnavailable):
        convert(amount, "SEK", table)


def test_convert_all_missing_rate_raises():
    """
    convert_all should propagate the same error for a batch containing a
    missing rate. The current bug lets the conversion fall back to a 1:1
    rate, so the test expects a RateUnavailable.
    """
    table = RateTable()
    amounts = [
        Money.from_major("50.00", "USD"),
        Money.from_major("30.00", "USD"),
    ]
    with pytest.raises(RateUnavailable):
        convert_all(amounts, "SEK", table)


def test_convert_with_valid_rate_returns_correct_amount():
    """
    With a proper USD→SEK rate, conversion must produce the mathematically
    correct result. This guards against a fix that merely adds the exception
    but still returns an incorrect amount.
    """
    table = RateTable()
    # Populate the table with the known rate for the test date (rate = 10.4)
    table.put("USD", "SEK", Decimal("10.4"))
    amount = Money.from_major("100.00", "USD")
    result = convert(amount, "SEK", table)
    expected = Money.from_major("1040.00", "SEK")
    assert result == expected
    # Invariant: the conversion respects the rate's decimal precision
    # (i.e., no rounding to the nearest whole number)
    assert result.minor == expected.minor
    # Ensure that converting back yields the original amount when using the inverse rate
    inverse_table = RateTable()
    inverse_table.put("SEK", "USD", Decimal("0.09615384615384615384615385"))  # 1/10.4
    roundtrip = convert(result, "USD", inverse_table)
    # Allow a small rounding tolerance due to decimal quantisation
    tolerance = Decimal("0.01")  # one cent
    diff = Decimal(roundtrip.minor) / Decimal(10 ** roundtrip.currency.exponent) - Decimal("100.00")
    assert abs(diff) <= tolerance
