import pytest
from ledgerline.api.app import build_app, reset_state
from ledgerline.api.router import Request


def test_retry_same_idempotency_key_returns_original_payment():
    """
    A client that retries a timed‑out request with the same Idempotency‑Key
    but a payload that differs only in key ordering must receive the original
    response (status 200) rather than a conflict error.
    """
    reset_state()
    app = build_app()

    key = "test-key"

    # First request – canonical ordering
    body_first = {
        "merchant_id": "m_1",
        "amount_minor": 2500,
        "currency": "USD",
    }
    resp_first = app.dispatch(
        Request("POST", "/v1/payments", body_first, {"Idempotency-Key": key})
    )
    assert resp_first.status == 201, "first request should create a payment"
    assert isinstance(resp_first.body, dict)
    assert "id" in resp_first.body

    # Second request – same logical payload, different key order
    body_retry = {
        "amount_minor": 2500,
        "currency": "USD",
        "merchant_id": "m_1",
    }
    resp_retry = app.dispatch(
        Request("POST", "/v1/payments", body_retry, {"Idempotency-Key": key})
    )
    # The retry must not raise IdempotencyConflict; it should return the stored response.
    assert resp_retry.status == 200, "retry with same Idempotency‑Key should return stored response"
    assert resp_retry.body == resp_first.body, "retry response must be identical to the original"
