"""Tests for ApiKeysResource."""
from __future__ import annotations

import json
import httpx
import pytest

from certwarden.models import ApiKey
from tests.conftest import API_KEY_PAYLOAD


def test_list_api_keys(client, mock_transport):
    without_full_key = {k: v for k, v in API_KEY_PAYLOAD.items() if k != "key"}
    mock_transport.get("/api/v1/api-keys").mock(
        return_value=httpx.Response(200, json=[without_full_key])
    )
    keys = client.api_keys.list()
    assert len(keys) == 1
    assert isinstance(keys[0], ApiKey)
    assert keys[0].name == "CI Pipeline"
    assert keys[0].key is None  # not in list response


def test_create_api_key(client, mock_transport):
    mock_transport.post("/api/v1/api-keys").mock(
        return_value=httpx.Response(201, json=API_KEY_PAYLOAD)
    )
    key = client.api_keys.create("CI Pipeline")
    assert isinstance(key, ApiKey)
    assert key.key == API_KEY_PAYLOAD["key"]  # full key present at creation
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["name"] == "CI Pipeline"


def test_delete_api_key(client, mock_transport):
    mock_transport.delete("/api/v1/api-keys/5").mock(
        return_value=httpx.Response(204)
    )
    client.api_keys.delete(5)  # Should not raise


def test_create_api_key_requires_pro(client, mock_transport):
    from certwarden.exceptions import PermissionError
    mock_transport.post("/api/v1/api-keys").mock(
        return_value=httpx.Response(403, json={"detail": "Pro tier required"})
    )
    with pytest.raises(PermissionError):
        client.api_keys.create("Test Key")


def test_delete_api_key_not_found(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.delete("/api/v1/api-keys/999").mock(
        return_value=httpx.Response(404, json={"detail": "API key not found"})
    )
    with pytest.raises(NotFoundError):
        client.api_keys.delete(999)
