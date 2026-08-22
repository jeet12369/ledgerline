import pytest
from decimal import Decimal

from ledgerline.fx.rates import RateTable, convert, RateUnavailable
from ledgerline.core.money import Money
from ledgerline.core.currency import get_currency


def test_usd_to_sek_uses_rate_not_identity():
    # 1 USD = 10 SEK
    table = RateTable()
    table.put("USD", "SEK", "10")
    amount_usd = Money.from_major(Decimal("5"), "USD")  # $5.00
    result = convert(amount_usd, "SEK", table)

    assert result.currency == "SEK"
    # SEK has 2 decimal places, so 50.00 SEK -> minor = 5000
    assert result.minor == 5000
    # Verify the major amount is exactly 50 SEK
    sek_currency = get_currency("SEK")
    major = Decimal(result.minor) / (10 ** sek_currency.exponent)
    assert major == Decimal("50")


def test_missing_rate_raises_rate_unavailable():
    table = RateTable()
    amount_usd = Money.from_major(Decimal("1"), "USD")
    with pytest.raises(RateUnavailable):
        convert(amount_usd, "JPY", table)  # no USD/JPY rate supplied


def test_convert_same_currency_returns_original():
    table = RateTable()
    amount_jpy = Money.from_major(Decimal("1234"), "JPY")  # 1234 JPY (exponent 0)
    result = convert(amount_jpy, "JPY", table)
    assert result == amount_jpy


def test_roundtrip_usd_sek_preserves_amount_within_tolerance():
    # 1 USD = 10 SEK (inverse will be computed automatically)
    table = RateTable()
    table.put("USD", "SEK", "10")
    original = Money.from_major(Decimal("123.45"), "USD")
    to_sek = convert(original, "SEK", table)
    back_to_usd = convert(to_sek, "USD", table)

    usd_currency = get_currency("USD")
    orig_major = Decimal(original.minor) / (10 ** usd_currency.exponent)
    back_major = Decimal(back_to_usd.minor) / (10 ** usd_currency.exponent)

    # Allow a tiny rounding difference due to integer minor conversion
    assert abs(orig_major - back_major) < Decimal("0.0001")
