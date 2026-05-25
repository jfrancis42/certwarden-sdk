"""
Shared pytest fixtures for the CertWarden SDK test suite.

All HTTP calls are intercepted with ``respx`` — no real network traffic.
"""
from __future__ import annotations

import pytest
import respx
import httpx

from certwarden.client import CertWardenClient

BASE = "https://test.certwarden.local"


def _make_transport(router: respx.MockRouter) -> httpx.MockTransport:
    """Wrap a respx MockRouter in a proper sync httpx.MockTransport."""
    return httpx.MockTransport(router.handler)


@pytest.fixture
def mock_transport():
    """Activate respx mock transport for the duration of a test."""
    with respx.mock(base_url=BASE, assert_all_called=False) as mock:
        yield mock


@pytest.fixture
def client(mock_transport):
    """A CertWardenClient pre-wired with a fake token, using the mock transport."""
    cw = CertWardenClient(base_url=BASE, token="test-token")
    cw._http = httpx.Client(
        base_url=BASE,
        transport=_make_transport(mock_transport),
        follow_redirects=True,
    )
    yield cw
    cw.close()


@pytest.fixture
def unauthed_client(mock_transport):
    """A CertWardenClient with no token."""
    cw = CertWardenClient(base_url=BASE)
    cw._http = httpx.Client(
        base_url=BASE,
        transport=_make_transport(mock_transport),
        follow_redirects=True,
    )
    yield cw
    cw.close()


# ── Shared response payloads ──────────────────────────────────────────────────

USER_PAYLOAD = {
    "id": 1,
    "email": "alice@example.com",
    "name": "Alice",
    "tier": "pro",
    "agency_name": None,
    "logo_path": None,
    "accent_color": "#64748b",
    "alert_email": "alice@example.com",
    "slack_webhook_url": None,
    "webhook_url": None,
    "digest_enabled": True,
    "team_owner_id": None,
    "team_role": "owner",
    "created_at": "2024-01-15T10:00:00Z",
}

TOKEN_PAYLOAD = {
    "access_token": "eyJhbGciOiJIUzI1NiJ9.test",
    "token_type": "bearer",
}

CLIENT_PAYLOAD = {
    "id": 10,
    "name": "Acme Corp",
    "contact_email": "acme@example.com",
    "notes": "Main client",
    "created_at": "2024-01-15T10:00:00Z",
    "domain_count": 3,
    "healthy_count": 2,
    "expiring_soon_count": 1,
    "critical_count": 0,
    "expired_count": 0,
    "error_count": 0,
    "unknown_count": 0,
    "status_page_enabled": False,
    "status_page_slug": None,
}

DOMAIN_PAYLOAD = {
    "id": 100,
    "domain_name": "example.com",
    "client_id": 10,
    "notes": None,
    "created_at": "2024-01-15T10:00:00Z",
    "overall_status": "valid",
    "ssl_status": "valid",
    "ssl_days_remaining": 60,
    "ssl_expiry_date": "2024-03-15T00:00:00Z",
    "ssl_issuer": "Let's Encrypt",
    "reg_status": "valid",
    "reg_days_remaining": 200,
    "reg_expiry_date": "2024-08-15T00:00:00Z",
    "dns_status": "unchanged",
    "spf_status": "valid",
    "dkim_status": "found",
    "dmarc_status": "valid",
    "blacklist_status": "clean",
    "https_redirect_status": "ok",
    "hsts_status": "present",
    "xfo_status": "present",
    "xcto_status": "present",
    "safe_browsing_status": "clean",
    "mx_status": "ok",
    "caa_status": "present",
    "dnssec_status": "unsigned",
    "lookalike_status": "none_found",
    "robots_txt_status": "ok",
    "security_grade": "A",
    "cms_type": "WordPress",
    "cms_version": "6.5.0",
    "cms_vuln_status": "clean",
    "subdomains": ["www.example.com", "mail.example.com"],
}

DASHBOARD_PAYLOAD = {
    "total_clients": 3,
    "total_domains": 15,
    "healthy": 10,
    "expiring_soon": 3,
    "expiring_critical": 1,
    "expired": 0,
    "error": 1,
    "unknown": 0,
    "urgent_domains": [
        {
            "id": 101,
            "domain_name": "urgent.example.com",
            "client_id": 10,
            "overall_status": "expiring_critical",
            "ssl_days_remaining": 3,
            "ssl_status": "expiring_critical",
            "reg_days_remaining": 90,
            "reg_status": "valid",
        }
    ],
}

API_KEY_PAYLOAD = {
    "id": 5,
    "name": "CI Pipeline",
    "key_prefix": "ds_abc1",
    "is_active": True,
    "created_at": "2024-01-15T10:00:00Z",
    "last_used_at": None,
    "key": "ds_abc1xxxxxxxxxxxxxxxxxxxxxxxxxxxx",
}

TEAM_MEMBER_PAYLOAD = {
    "id": 20,
    "email": "bob@example.com",
    "name": "Bob",
    "team_role": "admin",
    "created_at": "2024-02-01T09:00:00Z",
}

INVITATION_PAYLOAD = {
    "id": 7,
    "email": "carol@example.com",
    "role": "viewer",
    "expires_at": "2024-02-08T09:00:00Z",
    "accepted_at": None,
    "created_at": "2024-02-01T09:00:00Z",
}

DNS_CHANGE_PAYLOAD = {
    "id": 3,
    "detected_at": "2024-01-20T08:00:00Z",
    "summary": "A record changed",
    "old_snapshot": {"A": ["1.2.3.4"]},
    "new_snapshot": {"A": ["5.6.7.8"]},
}

SNAPSHOT_PAYLOAD = {
    "id": 50,
    "domain_id": 100,
    "snapshot_at": "2024-01-15T10:00:00Z",
    "ssl_days_remaining": 60,
    "reg_days_remaining": 200,
    "overall_status": "valid",
    "ssl_status": "valid",
    "reg_status": "valid",
    "security_grade": "A",
}

PORTAL_DATA_PAYLOAD = {
    "client_name": "Acme Corp",
    "agency_name": "My Agency",
    "accent_color": "#3b82f6",
    "logo_path": "/uploads/logos/logo.png",
    "domains": [
        {
            "id": 100,
            "domain_name": "example.com",
            "overall_status": "valid",
            "ssl_status": "valid",
            "ssl_expiry_date": "2024-03-15T00:00:00Z",
            "ssl_days_remaining": 60,
            "ssl_issuer": "Let's Encrypt",
            "reg_status": "valid",
            "reg_expiry_date": "2024-08-15T00:00:00Z",
            "reg_days_remaining": 200,
            "reg_registrar": "Namecheap",
            "dns_status": "unchanged",
            "dns_changed_at": None,
            "spf_status": "valid",
            "dkim_status": "found",
            "dmarc_status": "valid",
            "blacklist_status": "clean",
            "blacklist_listed_on": None,
        }
    ],
}

STATUS_PAGE_PAYLOAD = {
    "client_name": "Acme Corp",
    "agency_name": "My Agency",
    "accent_color": "#3b82f6",
    "logo_path": None,
    "domains": [
        {
            "domain_name": "example.com",
            "overall_status": "valid",
            "ssl_status": "valid",
            "ssl_days_remaining": 60,
            "reg_status": "valid",
            "reg_days_remaining": 200,
            "security_grade": "A",
            "spf_status": "valid",
            "dkim_status": "found",
            "dmarc_status": "valid",
            "blacklist_status": "clean",
            "safe_browsing_status": "clean",
        }
    ],
}

IMPORT_RESULT_PAYLOAD = {
    "imported": 5,
    "skipped": 1,
    "errors": [],
}
