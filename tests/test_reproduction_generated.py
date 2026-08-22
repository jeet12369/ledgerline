import pytest
from decimal import Decimal

from ledgerline.fx.rates import RateUnavailable, RateTable, convert, convert_all
from ledgerline.core.money import Money


def test_convert_raises_when_rate_missing():
    """
    A missing FX rate must cause the conversion to fail rather than silently using a 1:1 rate.
    The current buggy implementation returns the original amount, so this test will fail
    (no exception raised) until the bug is fixed.
    """
    empty_table = RateTable()  # no rates configured
    amount_usd = Money.from_major(Decimal("100.00"), "USD")
    with pytest.raises(RateUnavailable):
        convert(amount_usd, "SEK", empty_table)


def test_convert_and_convert_all_use_provided_rate():
    """
    When a rate is present, conversion must apply it correctly.
    This also verifies that convert_all aggregates converted amounts properly.
    """
    table = RateTable()
    # 1 USD = 10.4 SEK
    table.put("USD", "SEK", Decimal("10.4"))

    amount_usd = Money.from_major(Decimal("100.00"), "USD")
    expected_sek = Money.from_major(Decimal("1040.00"), "SEK")

    # single conversion
    assert convert(amount_usd, "SEK", table) == expected_sek

    # multiple conversions summed together
    amounts = [
        Money.from_major(Decimal("50.00"), "USD"),
        Money.from_major(Decimal("150.00"), "USD"),
    ]
    # 50 + 150 = 200 USD => 2080 SEK
    total_expected = Money.from_major(Decimal("2080.00"), "SEK")
    assert convert_all(amounts, "SEK", table) == total_expected

    # Invariant: converting the same amount twice yields the same result (idempotence)
    first = convert(amount_usd, "SEK", table)
    second = convert(amount_usd, "SEK", table)
    assert first == second
    assert first.minor == expected_sek.minor
    assert first.currency == expected_sek.currency
