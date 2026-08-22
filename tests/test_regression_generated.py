import pytest
import time
from src.ledgerline.payments.idempotency import (
    IdempotencyStore,
    IdempotencyConflict,
    fingerprint,
)


def test_lookup_and_remember_within_ttl_returns_original_response():
    store = IdempotencyStore(ttl_seconds=10)
    key = "abc123"
    body = {"amount": 100, "currency": "USD"}
    response = {"status": "ok", "receipt_id": "r1"}

    # First time: nothing stored yet
    assert store.lookup(key, body) is None

    # Remember the response
    store.remember(key, body, response)

    # Subsequent lookup within TTL returns the same response
    assert store.lookup(key, body) == response

    # Using a different body with same key should raise conflict
    with pytest.raises(IdempotencyConflict):
        store.lookup(key, {"amount": 200, "currency": "USD"})


def test_key_can_be_reused_after_ttl_expires():
    ttl = 5
    store = IdempotencyStore(ttl_seconds=ttl)
    key = "reuse-key"
    body = {"order_id": 42, "price": 9.99}
    first_response = {"status": "first"}
    second_response = {"status": "second"}

    # Store first response at a fixed time
    start = 1_600_000_000.0
    store.remember(key, body, first_response, now=start)

    # Lookup before TTL expires returns first response
    assert store.lookup(key, body, now=start + ttl - 1) == first_response

    # Lookup after TTL expires should return None (record removed)
    assert store.lookup(key, body, now=start + ttl + 1) is None

    # Now we can store a new response for the same key/body
    store.remember(key, body, second_response, now=start + ttl + 2)

    # Lookup now returns the new response
    assert store.lookup(key, body, now=start + ttl + 3) == second_response


def test_fingerprint_is_order_independent():
    dict_a = {"a": 1, "b": 2, "c": 3}
    dict_b = {"c": 3, "b": 2, "a": 1}
    # The fingerprint should be identical regardless of key order
    assert fingerprint(dict_a) == fingerprint(dict_b)

    # Changing a value changes the fingerprint
    dict_c = {"a": 1, "b": 2, "c": 4}
    assert fingerprint(dict_a) != fingerprint(dict_c)
