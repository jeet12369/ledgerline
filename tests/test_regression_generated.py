import pytest

# Import the functions and state from the module under test
from ledgerline.api.routes.accounts import add_payout_account, _reset_state, ACCOUNTS
from ledgerline.validation.iban import format_iban, normalize, validate_iban


def make_req(body: dict):
    """Create a minimal request object with a ``body`` attribute."""
    class DummyRequest:
        def __init__(self, body):
            self.body = body

    return DummyRequest(body)


def test_add_valid_account_stores_normalized_and_formatted():
    _reset_state()
    req = make_req(
        {
            "iban": "DE89 3704 0044 0532 0130 00",
            "merchant_id": "merchant_42",
        }
    )
    status, record = add_payout_account(req)

    assert status == 201
    # merchant id is echoed back
    assert record["merchant_id"] == "merchant_42"
    # IBAN is stored normalized (no spaces, uppercase)
    assert record["iban"] == "DE89370400440532013000"
    # formatted version contains spaces and matches the normalized version when spaces are removed
    assert record["iban_formatted"].replace(" ", "") == record["iban"]
    # id follows the expected pattern and the record is kept in the global ACCOUNTS dict
    assert record["id"].startswith("acct_")
    assert ACCOUNTS[record["id"]] is record


def test_add_unsupported_country_returns_error():
    _reset_state()
    # A valid Spanish IBAN (country code ES) which is not in SUPPORTED_COUNTRY_CODES
    req = make_req(
        {
            "iban": "ES91 2100 0418 4502 0005 1332",
            "merchant_id": "merchant_99",
        }
    )
    status, payload = add_payout_account(req)

    assert status == 422
    assert payload["error"]["code"] == "invalid_iban"
    assert "that IBAN is not one we can pay out to" in payload["error"]["message"]


def test_format_iban_is_idempotent_and_consistent():
    # A handful of known‑good IBANs from various supported countries
    sample_ibans = (
        "DE89370400440532013000",
        "GB29NWBK60161331926819",
        "FR1420041010050500013M02606",
        "NL91ABNA0417164300",
        "DE89 3704 0044 0532 0130 00",
    )
    for iban in sample_ibans:
        # Ensure the test data is indeed a valid IBAN according to the library
        assert validate_iban(iban)

        normalized = normalize(iban)
        formatted = format_iban(iban)

        # Formatting is idempotent
        assert format_iban(formatted) == formatted

        # Removing spaces from the formatted string yields the normalized representation
        assert formatted.replace(" ", "") == normalized
