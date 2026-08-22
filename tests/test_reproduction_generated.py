import pytest

from ledgerline.fx.rates import RateUnavailable, RateTable, convert
from ledgerline.core.money import Money


def test_convert_missing_rate_raises():
    """
    A merchant settling in SEK should not be paid when the USD/SEK rate is unavailable.
    The conversion function must raise ``RateUnavailable`` instead of silently using a 1:1 rate.
    """
    # Empty rate table – no USD→SEK entry
    empty_table = RateTable()

    # $100.00 represented as Money in USD
    amount_usd = Money.from_major("100.00", "USD")

    # Expect the conversion to fail with RateUnavailable
    with pytest.raises(RateUnavailable):
        convert(amount_usd, "SEK", empty_table)
