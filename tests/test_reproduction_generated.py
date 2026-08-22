import pytest

from ledgerline.api.routes.accounts import add_payout_account, _reset_state
from ledgerline.validation.iban import is_supported_country, normalize


@pytest.fixture(autouse=True)
def reset_accounts_state():
    """Ensure a clean in‑memory state for each test."""
    _reset_state()


def _make_request(merchant_id: str, iban: str):
    """Create a minimal request object with a ``body`` attribute expected by the route."""
    return type("Request", (), {"body": {"merchant_id": merchant_id, "iban": iban}})()


def test_add_payout_account_rejects_unsupported_country():
    """
    A payout account whose IBAN belongs to a country we do not support
    (e.g. Malta) must be rejected at onboarding.

    The validation layer should therefore return a 422 response with the
    ``invalid_iban`` error code.
    """
    malta_iban = "MT84MALT011000012345MTLCAST001S"

    # Invariant: the IBAN’s country is not in the supported list.
    assert not is_supported_country(malta_iban), "Malta should be an unsupported country"

    request = _make_request("merchant_1", malta_iban)
    status, payload = add_payout_account(request)

    assert status == 422, "Unsupported‑country IBAN must be rejected with HTTP 422"
    assert isinstance(payload, dict) and "error" in payload
    assert payload["error"]["code"] == "invalid_iban"
    assert "that IBAN is not one we can pay out to" in payload["error"]["message"]


def test_add_payout_account_accepts_supported_country():
    """
    A payout account whose IBAN belongs to a supported country (e.g. United Kingdom)
    must be accepted and stored.

    The route should return a 201 response and the normalized IBAN.
    """
    uk_iban = "GB82WEST12345698765432"

    # Invariant: the IBAN’s country is supported.
    assert is_supported_country(uk_iban), "GB should be a supported country"

    request = _make_request("merchant_2", uk_iban)
    status, payload = add_payout_account(request)

    assert status == 201, "Supported‑country IBAN must be accepted with HTTP 201"
    assert isinstance(payload, dict)
    assert payload["merchant_id"] == "merchant_2"
    # The stored IBAN must be the normalized (compact) form.
    assert payload["iban"] == normalize(uk_iban)
