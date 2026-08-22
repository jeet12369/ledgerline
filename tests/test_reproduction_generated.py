import pytest

from ledgerline.core.money import Money
from ledgerline.payments.authorization import authorize
from ledgerline.payments.capture import capture, OverCapture


def test_overcapture_multiple_partial_captures():
    """
    An authorization for $100 should reject a second partial capture that would cause the
    total captured amount to exceed the authorized hold.

    The current buggy implementation only checks the single capture amount against the
    authorization amount, allowing two $80 captures to succeed. The correct behavior is
    to raise OverCapture on the second capture.
    """
    auth = authorize("merchant_1", Money.from_major("100.00", "USD"))

    # First partial capture within the hold succeeds.
    capture(auth, Money.from_major("80.00", "USD"))

    # Second capture that would exceed the total authorized amount must be rejected.
    with pytest.raises(OverCapture):
        capture(auth, Money.from_major("80.00", "USD"))
