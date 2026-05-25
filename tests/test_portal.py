"""Tests for PortalResource."""
from __future__ import annotations

import httpx
import pytest

from certwarden.models import PortalData
from tests.conftest import PORTAL_DATA_PAYLOAD


def test_get_portal(client, mock_transport):
    token = "eyJ.portal.token"
    mock_transport.get(f"/api/v1/portal/{token}").mock(
        return_value=httpx.Response(200, json=PORTAL_DATA_PAYLOAD)
    )
    pd = client.portal.get(token)
    assert isinstance(pd, PortalData)
    assert pd.client_name == "Acme Corp"
    assert pd.agency_name == "My Agency"
    assert len(pd.domains) == 1


def test_portal_domain_fields(client, mock_transport):
    token = "tok123"
    mock_transport.get(f"/api/v1/portal/{token}").mock(
        return_value=httpx.Response(200, json=PORTAL_DATA_PAYLOAD)
    )
    pd = client.portal.get(token)
    dom = pd.domains[0]
    assert dom.domain_name == "example.com"
    assert dom.ssl_status == "valid"
    assert dom.ssl_days_remaining == 60
    assert dom.spf_status == "valid"
    assert dom.blacklist_status == "clean"


def test_portal_invalid_token(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.get("/api/v1/portal/bad-token").mock(
        return_value=httpx.Response(404, json={"detail": "Invalid or expired portal token"})
    )
    with pytest.raises(NotFoundError):
        client.portal.get("bad-token")


def test_portal_works_without_token(unauthed_client, mock_transport):
    """Portal endpoint should work without auth (token is the credential)."""
    tok = "magic-link-token"
    mock_transport.get(f"/api/v1/portal/{tok}").mock(
        return_value=httpx.Response(200, json=PORTAL_DATA_PAYLOAD)
    )
    pd = unauthed_client.portal.get(tok)
    assert isinstance(pd, PortalData)
