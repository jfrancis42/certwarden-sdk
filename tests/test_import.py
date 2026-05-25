"""Tests for ImportDomainsResource."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import httpx
import pytest

from certwarden.models import ImportResult
from tests.conftest import IMPORT_RESULT_PAYLOAD


def test_import_cloudflare(client, mock_transport):
    mock_transport.post("/api/v1/import/cloudflare").mock(
        return_value=httpx.Response(200, json=IMPORT_RESULT_PAYLOAD)
    )
    result = client.import_domains.from_cloudflare(
        client_id=10,
        api_token="cf-token-abc",
        zone_id="zone123",
    )
    assert isinstance(result, ImportResult)
    assert result.imported == 5
    assert result.skipped == 1

    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["client_id"] == 10
    assert req_body["api_token"] == "cf-token-abc"
    assert req_body["zone_id"] == "zone123"


def test_import_cloudflare_all_zones(client, mock_transport):
    mock_transport.post("/api/v1/import/cloudflare").mock(
        return_value=httpx.Response(200, json=IMPORT_RESULT_PAYLOAD)
    )
    client.import_domains.from_cloudflare(10, "token")
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert "zone_id" not in req_body


def test_import_namecheap(client, mock_transport):
    mock_transport.post("/api/v1/import/namecheap").mock(
        return_value=httpx.Response(200, json=IMPORT_RESULT_PAYLOAD)
    )
    result = client.import_domains.from_namecheap(
        client_id=10,
        api_key="nc-key",
        api_user="nc-user",
        client_ip="1.2.3.4",
    )
    assert isinstance(result, ImportResult)
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["api_key"] == "nc-key"
    assert req_body["client_ip"] == "1.2.3.4"


def test_import_namecheap_no_ip(client, mock_transport):
    mock_transport.post("/api/v1/import/namecheap").mock(
        return_value=httpx.Response(200, json=IMPORT_RESULT_PAYLOAD)
    )
    client.import_domains.from_namecheap(10, "key", "user")
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert "client_ip" not in req_body


def test_import_csv(client, mock_transport):
    mock_transport.post("/api/v1/import/csv").mock(
        return_value=httpx.Response(200, json=IMPORT_RESULT_PAYLOAD)
    )
    # Create a temp CSV file
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
        f.write("domain\nexample.com\ntest.org\n")
        tmp_path = f.name

    try:
        result = client.import_domains.from_csv(10, tmp_path)
        assert isinstance(result, ImportResult)
        assert result.imported == 5
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def test_import_with_errors(client, mock_transport):
    payload = {"imported": 2, "skipped": 0, "errors": ["invalid.domain!", "no-tld"]}
    mock_transport.post("/api/v1/import/cloudflare").mock(
        return_value=httpx.Response(200, json=payload)
    )
    result = client.import_domains.from_cloudflare(10, "token")
    assert result.errors == ["invalid.domain!", "no-tld"]


def test_import_requires_pro(client, mock_transport):
    from certwarden.exceptions import PermissionError
    mock_transport.post("/api/v1/import/cloudflare").mock(
        return_value=httpx.Response(403, json={"detail": "Pro tier required"})
    )
    with pytest.raises(PermissionError):
        client.import_domains.from_cloudflare(10, "token")
