"""Tests for the base HTTP client: error mapping, auth header injection, context manager."""
from __future__ import annotations

import pytest
import respx
import httpx

from certwarden.client import CertWardenClient
from certwarden.exceptions import (
    AuthenticationError,
    PermissionError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ServerError,
    TransportError,
    CertWardenError,
)
from tests.conftest import _make_transport  # noqa: F401 — re-exported for local use

BASE = "https://test.certwarden.local"


def _make_client(mock_transport, token: str | None = "tok") -> CertWardenClient:
    cw = CertWardenClient(base_url=BASE, token=token)
    cw._http = httpx.Client(
        base_url=BASE,
        transport=_make_transport(mock_transport),
        follow_redirects=True,
    )
    return cw


# ── Auth header ───────────────────────────────────────────────────────────────

def test_auth_header_sent(mock_transport):
    cw = _make_client(mock_transport, "my-token")
    mock_transport.get("/api/v1/health").mock(
        return_value=httpx.Response(200, json={"status": "ok"})
    )
    cw.get("/api/v1/health")
    req = mock_transport.calls.last.request
    assert req.headers["Authorization"] == "Bearer my-token"
    cw.close()


def test_no_auth_header_when_no_token(mock_transport):
    cw = _make_client(mock_transport, token=None)
    mock_transport.get("/api/v1/health").mock(
        return_value=httpx.Response(200, json={"status": "ok"})
    )
    cw.get("/api/v1/health")
    req = mock_transport.calls.last.request
    assert "Authorization" not in req.headers
    cw.close()


def test_set_token_updates_header(mock_transport):
    cw = _make_client(mock_transport, token=None)
    cw.set_token("new-token")
    mock_transport.get("/api/v1/health").mock(
        return_value=httpx.Response(200, json={"status": "ok"})
    )
    cw.get("/api/v1/health")
    req = mock_transport.calls.last.request
    assert req.headers["Authorization"] == "Bearer new-token"
    cw.close()


# ── Error mapping ─────────────────────────────────────────────────────────────

@pytest.mark.parametrize("status_code,exc_type", [
    (401, AuthenticationError),
    (403, PermissionError),
    (404, NotFoundError),
    (422, ValidationError),
    (429, RateLimitError),
    (500, ServerError),
    (503, ServerError),
])
def test_http_errors_raise_typed_exceptions(mock_transport, status_code, exc_type):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/test").mock(
        return_value=httpx.Response(status_code, json={"detail": "error detail"})
    )
    with pytest.raises(exc_type) as exc_info:
        cw.get("/api/v1/test")
    assert exc_info.value.status_code == status_code
    cw.close()


def test_other_4xx_raises_base_certwarden_error(mock_transport):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/test").mock(
        return_value=httpx.Response(409, json={"detail": "conflict"})
    )
    with pytest.raises(CertWardenError) as exc_info:
        cw.get("/api/v1/test")
    assert exc_info.value.status_code == 409
    cw.close()


def test_transport_error_wrapped(mock_transport):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/test").mock(
        side_effect=httpx.ConnectError("connection refused")
    )
    with pytest.raises(TransportError):
        cw.get("/api/v1/test")
    cw.close()


def test_error_detail_extracted_from_json(mock_transport):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/test").mock(
        return_value=httpx.Response(404, json={"detail": "Domain not found"})
    )
    with pytest.raises(NotFoundError) as exc_info:
        cw.get("/api/v1/test")
    assert "Domain not found" in exc_info.value.detail
    cw.close()


def test_error_falls_back_to_text_when_no_json(mock_transport):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/test").mock(
        return_value=httpx.Response(500, text="Internal Server Error")
    )
    with pytest.raises(ServerError):
        cw.get("/api/v1/test")
    cw.close()


# ── Context manager ───────────────────────────────────────────────────────────

def test_context_manager(mock_transport):
    with CertWardenClient(base_url=BASE, token="tok") as cw:
        cw._http = httpx.Client(
            base_url=BASE,
            transport=_make_transport(mock_transport),
            follow_redirects=True,
        )
        mock_transport.get("/api/v1/health").mock(
            return_value=httpx.Response(200, json={"status": "ok"})
        )
        result = cw.get("/api/v1/health")
    assert result == {"status": "ok"}


# ── Binary response (PDF) ─────────────────────────────────────────────────────

def test_binary_response_returned_as_bytes(mock_transport):
    cw = _make_client(mock_transport)
    mock_transport.get("/api/v1/reports/1").mock(
        return_value=httpx.Response(
            200,
            content=b"%PDF-1.4 mock",
            headers={"content-type": "application/pdf"},
        )
    )
    result = cw._request("GET", "/api/v1/reports/1", extra_headers={"Accept": "application/pdf"})
    assert isinstance(result, bytes)
    assert result.startswith(b"%PDF")
    cw.close()
