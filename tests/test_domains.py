"""Tests for DomainsResource."""
from __future__ import annotations

import json
import httpx
import pytest

from certwarden.models import Domain, DnsChange, DomainSnapshot, SubdomainResult
from tests.conftest import DOMAIN_PAYLOAD, DNS_CHANGE_PAYLOAD, SNAPSHOT_PAYLOAD


def test_list_domains(client, mock_transport):
    mock_transport.get("/api/v1/clients/10/domains").mock(
        return_value=httpx.Response(200, json=[DOMAIN_PAYLOAD])
    )
    domains = client.domains.list(10)
    assert len(domains) == 1
    assert isinstance(domains[0], Domain)
    assert domains[0].domain_name == "example.com"


def test_list_all_domains(client, mock_transport):
    mock_transport.get("/api/v1/domains").mock(
        return_value=httpx.Response(200, json=[DOMAIN_PAYLOAD])
    )
    domains = client.domains.list_all()
    assert len(domains) == 1


def test_get_domain(client, mock_transport):
    mock_transport.get("/api/v1/domains/100").mock(
        return_value=httpx.Response(200, json=DOMAIN_PAYLOAD)
    )
    d = client.domains.get(100)
    assert d.id == 100
    assert d.ssl_days_remaining == 60


def test_create_domain(client, mock_transport):
    mock_transport.post("/api/v1/domains").mock(
        return_value=httpx.Response(201, json=DOMAIN_PAYLOAD)
    )
    d = client.domains.create(10, "example.com", notes="Primary site")
    assert isinstance(d, Domain)
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["domain_name"] == "example.com"
    assert req_body["client_id"] == 10
    assert req_body["notes"] == "Primary site"


def test_create_domain_no_notes(client, mock_transport):
    mock_transport.post("/api/v1/domains").mock(
        return_value=httpx.Response(201, json=DOMAIN_PAYLOAD)
    )
    client.domains.create(10, "example.com")
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert "notes" not in req_body


def test_update_domain(client, mock_transport):
    updated = {**DOMAIN_PAYLOAD, "notes": "Updated notes"}
    mock_transport.patch("/api/v1/domains/100").mock(
        return_value=httpx.Response(200, json=updated)
    )
    d = client.domains.update(100, notes="Updated notes")
    assert d.notes == "Updated notes"


def test_delete_domain(client, mock_transport):
    mock_transport.delete("/api/v1/domains/100").mock(
        return_value=httpx.Response(204)
    )
    client.domains.delete(100)  # Should not raise


def test_trigger_check(client, mock_transport):
    mock_transport.post("/api/v1/domains/100/check").mock(
        return_value=httpx.Response(200, json=DOMAIN_PAYLOAD)
    )
    d = client.domains.trigger_check(100)
    assert isinstance(d, Domain)


def test_get_dns_changes(client, mock_transport):
    mock_transport.get("/api/v1/domains/100/dns-changes").mock(
        return_value=httpx.Response(200, json=[DNS_CHANGE_PAYLOAD])
    )
    changes = client.domains.get_dns_changes(100)
    assert len(changes) == 1
    assert isinstance(changes[0], DnsChange)
    assert changes[0].summary == "A record changed"


def test_get_history(client, mock_transport):
    mock_transport.get("/api/v1/domains/100/history").mock(
        return_value=httpx.Response(200, json=[SNAPSHOT_PAYLOAD])
    )
    snaps = client.domains.get_history(100, days=90)
    assert len(snaps) == 1
    assert isinstance(snaps[0], DomainSnapshot)
    # Verify the 'days' param was sent
    request = mock_transport.calls.last.request
    assert "days=90" in str(request.url)


def test_get_history_default_days(client, mock_transport):
    mock_transport.get("/api/v1/domains/100/history").mock(
        return_value=httpx.Response(200, json=[SNAPSHOT_PAYLOAD])
    )
    client.domains.get_history(100)
    request = mock_transport.calls.last.request
    assert "days=90" in str(request.url)


def test_get_subdomains(client, mock_transport):
    payload = {
        "domain_name": "example.com",
        "subdomains": ["www.example.com", "mail.example.com"],
        "checked_at": "2024-01-15T10:00:00Z",
    }
    mock_transport.get("/api/v1/domains/100/subdomains").mock(
        return_value=httpx.Response(200, json=payload)
    )
    sr = client.domains.get_subdomains(100)
    assert isinstance(sr, SubdomainResult)
    assert "www.example.com" in sr.subdomains


def test_domain_not_found(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.get("/api/v1/domains/999").mock(
        return_value=httpx.Response(404, json={"detail": "Domain not found"})
    )
    with pytest.raises(NotFoundError):
        client.domains.get(999)


def test_domain_all_status_values(client, mock_transport):
    for status in ("valid", "expiring_soon", "expiring_critical", "expired", "error", "unknown"):
        payload = {**DOMAIN_PAYLOAD, "ssl_status": status}
        mock_transport.get("/api/v1/domains/100").mock(
            return_value=httpx.Response(200, json=payload)
        )
        d = client.domains.get(100)
        assert d.ssl_status == status
