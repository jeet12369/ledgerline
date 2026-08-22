import itertools

import pytest

from src.ledgerline.api.routes import accounts as acct_mod


class DummyRequest:
    def __init__(self, body):
        self.body = body


@pytest.fixture(autouse=True)
def reset_state():
    # Clear stored accounts and reset the ID generator before each test
    acct_mod._reset_state()
    acct_mod._account_seq = itertools.count(1)
    yield
    acct_mod._reset_state()


def test_add_valid_account_returns_created_record(monkeypatch):
    # Force validation helpers to behave predictably
    monkeypatch.setattr(acct_mod, "validate_iban", lambda iban: True)
    monkeypatch.setattr(acct_mod, "is_supported_country", lambda iban: True)
    monkeypatch.setattr(acct_mod, "normalize", lambda iban: iban.replace(" ", "").upper())
    monkeypatch.setattr(acct_mod, "format_iban", lambda iban: " ".join([iban[i : i + 4] for i in range(0, len(iban), 4)]))

    request = DummyRequest(
        {
            "merchant_id": "m_12345",
            "iban": "GB33BUKB20201555555555",
        }
    )
    status, record = acct_mod.add_payout_account(request)

    assert status == 201
    assert record["id"] == "acct_000001"
    assert record["merchant_id"] == "m_12345"
    assert record["iban"] == "GB33BUKB20201555555555"
    assert record["iban_formatted"] == "GB33 BUKB 2020 1555 5555 55"
    assert record["verified"] is False
    # Ensure the record is stored in the global ACCOUNTS dict
    assert acct_mod.ACCOUNTS[record["id"]] is record


def test_add_invalid_iban_returns_error(monkeypatch):
    # Simulate an invalid IBAN
    monkeypatch.setattr(acct_mod, "validate_iban", lambda iban: False)
    # is_supported_country should not be called, but set it anyway
    monkeypatch.setattr(acct_mod, "is_supported_country", lambda iban: True)

    request = DummyRequest(
        {
            "merchant_id": "m_67890",
            "iban": "INVALIDIBAN",
        }
    )
    status, payload = acct_mod.add_payout_account(request)

    assert status == 422
    assert "error" in payload
    assert payload["error"]["code"] == "invalid_iban"
    assert "that IBAN is not one we can pay out to" in payload["error"]["message"]
    # No account should have been created
    assert not acct_mod.ACCOUNTS


def test_multiple_accounts_have_unique_incrementing_ids(monkeypatch):
    # Make all IBANs appear valid
    monkeypatch.setattr(acct_mod, "validate_iban", lambda iban: True)
    monkeypatch.setattr(acct_mod, "is_supported_country", lambda iban: True)
    monkeypatch.setattr(acct_mod, "normalize", lambda iban: iban)
    monkeypatch.setattr(acct_mod, "format_iban", lambda iban: iban)

    req1 = DummyRequest({"merchant_id": "m1", "iban": "DE89370400440532013000"})
    req2 = DummyRequest({"merchant_id": "m2", "iban": "FR7630006000011234567890189"})

    status1, rec1 = acct_mod.add_payout_account(req1)
    status2, rec2 = acct_mod.add_payout_account(req2)

    assert status1 == 201
    assert status2 == 201
    assert rec1["id"] == "acct_000001"
    assert rec2["id"] == "acct_000002"
    # IDs must be unique
    assert rec1["id"] != rec2["id"]
    # The global store reflects both accounts
    assert set(acct_mod.ACCOUNTS.keys()) == {rec1["id"], rec2["id"]}
