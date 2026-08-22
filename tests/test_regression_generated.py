import pytest
from datetime import datetime, timezone

from ledgerline.core.money import Money
from ledgerline.payments.capture import capture, capture_full, OverCapture


class DummyAuth:
    """A minimal stand‑in for Authorization used for testing capture logic."""
    def __init__(self, auth_id: str, amount: Money):
        self.auth_id = auth_id
        self.amount = amount
        self.currency = amount.currency
        self.captured = []          # type: list[Money]
        self.voided = False
        self.created_at = datetime.now(timezone.utc)

    def is_expired(self, now: datetime) -> bool:
        # For the purposes of these tests the authorization never expires.
        return False

    def remaining(self) -> Money:
        # Compute the remaining authorized amount.
        remaining = self.amount
        for cap in self.captured:
            remaining -= cap
        return remaining


def test_capture_respects_authorization_ceiling():
    """Regression test for the bug where captures could exceed the authorized amount."""
    auth = DummyAuth("auth-1", Money(100, "USD"))

    # First capture within the limit should succeed.
    captured_one = capture(auth, Money(60, "USD"))
    assert captured_one == Money(60, "USD")
    assert auth.captured == [Money(60, "USD")]
    assert auth.remaining() == Money(40, "USD")

    # Second capture that would exceed the remaining amount must raise OverCapture.
    with pytest.raises(OverCapture) as exc:
        capture(auth, Money(50, "USD"))
    assert "cannot capture" in str(exc.value)
    # State must be unchanged after the failed capture.
    assert auth.captured == [Money(60, "USD")]
    assert auth.remaining() == Money(40, "USD")


def test_capture_full_captures_exact_remaining_amount():
    """Capture_full should capture exactly the remaining authorized amount."""
    auth = DummyAuth("auth-2", Money(80, "USD"))

    # Capture a partial amount first.
    first = capture(auth, Money(30, "USD"))
    assert first == Money(30, "USD")
    assert auth.remaining() == Money(50, "USD")

    # Now capture the full remaining amount.
    full = capture_full(auth)
    assert full == Money(50, "USD")
    # After full capture nothing should remain.
    assert auth.remaining() == Money(0, "USD")
    # The captured list should contain both captures.
    assert auth.captured == [Money(30, "USD"), Money(50, "USD")]
