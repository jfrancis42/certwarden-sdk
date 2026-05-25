"""Tests for StatusResource."""
from __future__ import annotations

import httpx
import pytest

from certwarden.models import StatusPageData
from tests.conftest import STATUS_PAGE_PAYLOAD


def test_get_status_page(client, mock_transport):
    mock_transport.get("/api/v1/status/acme-corp").mock(
        return_value=httpx.Response(200, json=STATUS_PAGE_PAYLOAD)
    )
    sp = client.status.get("acme-corp")
    assert isinstance(sp, StatusPageData)
    assert sp.client_name == "Acme Corp"
    assert len(sp.domains) == 1


def test_status_page_domain_fields(client, mock_transport):
    mock_transport.get("/api/v1/status/acme-corp").mock(
        return_value=httpx.Response(200, json=STATUS_PAGE_PAYLOAD)
    )
    sp = client.status.get("acme-corp")
    dom = sp.domains[0]
    assert dom.domain_name == "example.com"
    assert dom.overall_status == "valid"
    assert dom.security_grade == "A"
    assert dom.safe_browsing_status == "clean"
    assert dom.ssl_days_remaining == 60


def test_status_page_not_found(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.get("/api/v1/status/unknown-slug").mock(
        return_value=httpx.Response(404, json={"detail": "Status page not found"})
    )
    with pytest.raises(NotFoundError):
        client.status.get("unknown-slug")


def test_status_page_works_without_auth(unauthed_client, mock_transport):
    """Status page should be publicly accessible without authentication."""
    mock_transport.get("/api/v1/status/my-client").mock(
        return_value=httpx.Response(200, json=STATUS_PAGE_PAYLOAD)
    )
    sp = unauthed_client.status.get("my-client")
    assert isinstance(sp, StatusPageData)


def test_status_page_empty_domains(client, mock_transport):
    payload = {**STATUS_PAGE_PAYLOAD, "domains": []}
    mock_transport.get("/api/v1/status/empty").mock(
        return_value=httpx.Response(200, json=payload)
    )
    sp = client.status.get("empty")
    assert sp.domains == []
