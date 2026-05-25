"""Tests for AuthResource."""
from __future__ import annotations

import httpx
import pytest

from certwarden.models import User, TokenResponse
from tests.conftest import USER_PAYLOAD, TOKEN_PAYLOAD


def test_login_stores_token(client, mock_transport):
    mock_transport.post("/api/v1/auth/login").mock(
        return_value=httpx.Response(200, json=TOKEN_PAYLOAD)
    )
    tok = client.auth.login("alice@example.com", "password123")
    assert isinstance(tok, TokenResponse)
    assert tok.access_token == TOKEN_PAYLOAD["access_token"]
    # Token should be stored in the client
    assert client._token == tok.access_token


def test_register(client, mock_transport):
    mock_transport.post("/api/v1/auth/register").mock(
        return_value=httpx.Response(200, json=TOKEN_PAYLOAD)
    )
    tok = client.auth.register("new@example.com", "password", name="New User")
    assert isinstance(tok, TokenResponse)


def test_me(client, mock_transport):
    mock_transport.get("/api/v1/auth/me").mock(
        return_value=httpx.Response(200, json=USER_PAYLOAD)
    )
    user = client.auth.me()
    assert isinstance(user, User)
    assert user.email == "alice@example.com"
    assert user.tier == "pro"


def test_update_me_partial(client, mock_transport):
    updated = {**USER_PAYLOAD, "name": "Alice B", "digest_enabled": False}
    mock_transport.patch("/api/v1/auth/me").mock(
        return_value=httpx.Response(200, json=updated)
    )
    user = client.auth.update_me(name="Alice B", digest_enabled=False)
    assert user.name == "Alice B"
    # Verify only the supplied fields are in the request body
    body = mock_transport.calls.last.request
    import json
    payload = json.loads(body.content)
    assert "name" in payload
    assert "digest_enabled" in payload
    assert "email" not in payload


def test_update_me_empty_payload_allowed(client, mock_transport):
    mock_transport.patch("/api/v1/auth/me").mock(
        return_value=httpx.Response(200, json=USER_PAYLOAD)
    )
    user = client.auth.update_me()  # no-op patch
    assert isinstance(user, User)


def test_change_password(client, mock_transport):
    mock_transport.post("/api/v1/auth/me/password").mock(
        return_value=httpx.Response(200, json={"detail": "Password changed"})
    )
    client.auth.change_password("old", "new")  # Should not raise


def test_delete_logo(client, mock_transport):
    mock_transport.delete("/api/v1/auth/me/logo").mock(
        return_value=httpx.Response(200, json=USER_PAYLOAD)
    )
    user = client.auth.delete_logo()
    assert isinstance(user, User)


def test_login_raises_on_401(client, mock_transport):
    from certwarden.exceptions import AuthenticationError
    mock_transport.post("/api/v1/auth/login").mock(
        return_value=httpx.Response(401, json={"detail": "Invalid credentials"})
    )
    with pytest.raises(AuthenticationError):
        client.auth.login("bad@example.com", "wrong")
