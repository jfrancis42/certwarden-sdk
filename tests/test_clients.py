"""Tests for ClientsResource."""
from __future__ import annotations

import json
import httpx
import pytest

from certwarden.models import Client, PortalToken
from tests.conftest import CLIENT_PAYLOAD


def test_list_clients(client, mock_transport):
    mock_transport.get("/api/v1/clients").mock(
        return_value=httpx.Response(200, json=[CLIENT_PAYLOAD])
    )
    clients = client.clients.list()
    assert len(clients) == 1
    assert isinstance(clients[0], Client)
    assert clients[0].name == "Acme Corp"


def test_get_client(client, mock_transport):
    mock_transport.get("/api/v1/clients/10").mock(
        return_value=httpx.Response(200, json=CLIENT_PAYLOAD)
    )
    c = client.clients.get(10)
    assert c.id == 10


def test_create_client(client, mock_transport):
    mock_transport.post("/api/v1/clients").mock(
        return_value=httpx.Response(201, json=CLIENT_PAYLOAD)
    )
    c = client.clients.create("Acme Corp", contact_email="acme@example.com")
    assert isinstance(c, Client)
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["name"] == "Acme Corp"
    assert req_body["contact_email"] == "acme@example.com"


def test_create_client_minimal(client, mock_transport):
    mock_transport.post("/api/v1/clients").mock(
        return_value=httpx.Response(201, json=CLIENT_PAYLOAD)
    )
    c = client.clients.create("Minimal Client")
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert "contact_email" not in req_body
    assert "notes" not in req_body


def test_update_client(client, mock_transport):
    updated = {**CLIENT_PAYLOAD, "name": "Acme Corp 2"}
    mock_transport.patch("/api/v1/clients/10").mock(
        return_value=httpx.Response(200, json=updated)
    )
    c = client.clients.update(10, name="Acme Corp 2")
    assert c.name == "Acme Corp 2"


def test_delete_client(client, mock_transport):
    mock_transport.delete("/api/v1/clients/10").mock(
        return_value=httpx.Response(204)
    )
    client.clients.delete(10)  # Should not raise


def test_create_portal_token(client, mock_transport):
    portal_payload = {
        "token": "eyJ.portal.token",
        "expires_at": "2024-02-01T10:00:00Z",
        "portal_url": "https://app.certwarden.com/portal/eyJ.portal.token",
    }
    mock_transport.post("/api/v1/clients/10/portal-token").mock(
        return_value=httpx.Response(200, json=portal_payload)
    )
    pt = client.clients.create_portal_token(10)
    assert isinstance(pt, PortalToken)
    assert pt.token == "eyJ.portal.token"
    from datetime import datetime
    assert isinstance(pt.expires_at, datetime)


def test_delete_portal_token(client, mock_transport):
    mock_transport.delete("/api/v1/clients/10/portal-token").mock(
        return_value=httpx.Response(204)
    )
    client.clients.delete_portal_token(10)  # Should not raise


def test_update_status_page(client, mock_transport):
    updated = {**CLIENT_PAYLOAD, "status_page_enabled": True, "status_page_slug": "acme"}
    mock_transport.patch("/api/v1/clients/10/status-page").mock(
        return_value=httpx.Response(200, json=updated)
    )
    c = client.clients.update_status_page(10, status_page_enabled=True, status_page_slug="acme")
    assert c.status_page_enabled is True
    assert c.status_page_slug == "acme"


def test_get_client_not_found(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.get("/api/v1/clients/999").mock(
        return_value=httpx.Response(404, json={"detail": "Client not found"})
    )
    with pytest.raises(NotFoundError):
        client.clients.get(999)
