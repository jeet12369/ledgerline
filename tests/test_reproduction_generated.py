import pytest

from ledgerline.api.routes.accounts import add_payout_account, _reset_state


def _make_request(body: dict):
    """Create a minimal request object with a ``body`` attribute."""
    return type("Request", (), {"body": body})()


def test_add_payout_account_rejects_unsupported_country():
    """
    A payout account from a country we are not licensed to pay out to (e.g. Malta)
    must be rejected at onboarding. The endpoint should return a 422 status with
    the specific error code/message defined in the handler.
    """
    _reset_state()
    request = _make_request(
        {
            "iban": "MT84MALT011000012345MTLCAST001S",
            "merchant_id": "merchant_123",
        }
    )
    status, payload = add_payout_account(request)

    assert status == 422, "Unsupported‑country IBAN should be rejected with 422"
    assert isinstance(payload, dict), "Payload must be a dict on error"
    error = payload.get("error", {})
    assert error.get("code") == "invalid_iban", "Error code must be 'invalid_iban'"
    assert (
        "that IBAN is not one we can pay out to" in error.get("message", "")
    ), "Error message must explain the rejection"


def test_add_payout_account_accepts_supported_country():
    """
    A payout account from a supported country (e.g. United Kingdom) must be accepted.
    The endpoint should return a 201 status and store the normalized and formatted IBAN.
    """
    _reset_state()
    request = _make_request(
        {
            "iban": "GB82WEST12345698765432",
            "merchant_id": "merchant_456",
        }
    )
    status, payload = add_payout_account(request)

    assert status == 201, "Supported‑country IBAN should be accepted with 201"
    assert isinstance(payload, dict), "Payload must be a dict on success"
    assert payload["merchant_id"] == "merchant_456"
    # Normalized IBAN: uppercase, no spaces
    assert payload["iban"] == "GB82WEST12345698765432"
    # Formatted IBAN: groups of four characters
    assert payload["iban_formatted"] == "GB82 WEST 1234 5698 7654 32"
    # Record should be marked as not yet verified
    assert payload["verified"] is False
