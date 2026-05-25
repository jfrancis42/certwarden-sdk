"""Tests for model deserialization: datetime parsing, optional fields, lists."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from certwarden.models import (
    User,
    TokenResponse,
    Client,
    PortalToken,
    Domain,
    DnsChange,
    DomainSnapshot,
    SubdomainResult,
    UrgentDomain,
    DashboardStats,
    ApiKey,
    ImportResult,
    TeamMember,
    Invitation,
    PortalDomain,
    PortalData,
    StatusPageDomain,
    StatusPageData,
    HealthStatus,
    _dt,
)
from tests.conftest import (
    USER_PAYLOAD,
    TOKEN_PAYLOAD,
    CLIENT_PAYLOAD,
    DOMAIN_PAYLOAD,
    DASHBOARD_PAYLOAD,
    API_KEY_PAYLOAD,
    TEAM_MEMBER_PAYLOAD,
    INVITATION_PAYLOAD,
    DNS_CHANGE_PAYLOAD,
    SNAPSHOT_PAYLOAD,
    PORTAL_DATA_PAYLOAD,
    STATUS_PAGE_PAYLOAD,
    IMPORT_RESULT_PAYLOAD,
)


# ── _dt helper ────────────────────────────────────────────────────────────────

def test_dt_none():
    assert _dt(None) is None


def test_dt_z_suffix():
    result = _dt("2024-01-15T10:00:00Z")
    assert isinstance(result, datetime)
    assert result.tzinfo is not None


def test_dt_plus_offset():
    result = _dt("2024-01-15T10:00:00+00:00")
    assert isinstance(result, datetime)


def test_dt_no_tz():
    result = _dt("2024-01-15T10:00:00")
    assert isinstance(result, datetime)


# ── User ─────────────────────────────────────────────────────────────────────

def test_user_from_dict():
    u = User.from_dict(USER_PAYLOAD)
    assert u.id == 1
    assert u.email == "alice@example.com"
    assert u.tier == "pro"
    assert isinstance(u.created_at, datetime)
    assert u.digest_enabled is True
    assert u.team_owner_id is None


def test_user_defaults_for_missing_optional():
    u = User.from_dict({"id": 1, "email": "x@x.com"})
    assert u.tier == "free"
    assert u.accent_color == "#64748b"
    assert u.digest_enabled is False
    assert u.team_role == "owner"
    assert u.created_at is None


# ── TokenResponse ─────────────────────────────────────────────────────────────

def test_token_response_from_dict():
    t = TokenResponse.from_dict(TOKEN_PAYLOAD)
    assert t.access_token == "eyJhbGciOiJIUzI1NiJ9.test"
    assert t.token_type == "bearer"


# ── Client ────────────────────────────────────────────────────────────────────

def test_client_from_dict():
    c = Client.from_dict(CLIENT_PAYLOAD)
    assert c.id == 10
    assert c.name == "Acme Corp"
    assert c.domain_count == 3
    assert c.status_page_enabled is False
    assert isinstance(c.created_at, datetime)


def test_client_zero_counts_when_missing():
    c = Client.from_dict({"id": 1, "name": "X", "contact_email": None, "notes": None})
    assert c.domain_count == 0
    assert c.healthy_count == 0


# ── Domain ────────────────────────────────────────────────────────────────────

def test_domain_from_dict_full():
    d = Domain.from_dict(DOMAIN_PAYLOAD)
    assert d.id == 100
    assert d.domain_name == "example.com"
    assert d.ssl_status == "valid"
    assert d.ssl_days_remaining == 60
    assert isinstance(d.ssl_expiry_date, datetime)
    assert d.security_grade == "A"
    assert d.cms_type == "WordPress"
    assert d.subdomains == ["www.example.com", "mail.example.com"]


def test_domain_unknown_defaults():
    d = Domain.from_dict({"id": 1, "domain_name": "x.com", "client_id": 1,
                          "overall_status": "unknown"})
    assert d.ssl_status == "unknown"
    assert d.reg_status == "unknown"
    assert d.dns_status == "unknown"
    assert d.security_grade is None
    assert d.subdomains is None


# ── DnsChange ─────────────────────────────────────────────────────────────────

def test_dns_change_from_dict():
    dc = DnsChange.from_dict(DNS_CHANGE_PAYLOAD)
    assert dc.id == 3
    assert dc.summary == "A record changed"
    assert dc.old_snapshot == {"A": ["1.2.3.4"]}
    assert dc.new_snapshot == {"A": ["5.6.7.8"]}
    assert isinstance(dc.detected_at, datetime)


# ── DomainSnapshot ────────────────────────────────────────────────────────────

def test_snapshot_from_dict():
    s = DomainSnapshot.from_dict(SNAPSHOT_PAYLOAD)
    assert s.id == 50
    assert s.ssl_days_remaining == 60
    assert s.security_grade == "A"
    assert isinstance(s.snapshot_at, datetime)


# ── SubdomainResult ───────────────────────────────────────────────────────────

def test_subdomain_result_from_dict():
    sr = SubdomainResult.from_dict({
        "domain_name": "example.com",
        "subdomains": ["www.example.com"],
        "checked_at": "2024-01-15T10:00:00Z",
    })
    assert sr.domain_name == "example.com"
    assert "www.example.com" in sr.subdomains


def test_subdomain_result_empty_list():
    sr = SubdomainResult.from_dict({"domain_name": "example.com", "subdomains": None})
    assert sr.subdomains == []


# ── DashboardStats ────────────────────────────────────────────────────────────

def test_dashboard_stats_from_dict():
    s = DashboardStats.from_dict(DASHBOARD_PAYLOAD)
    assert s.total_domains == 15
    assert s.expired == 0
    assert len(s.urgent_domains) == 1
    ud = s.urgent_domains[0]
    assert ud.domain_name == "urgent.example.com"
    assert ud.ssl_status == "expiring_critical"


def test_dashboard_empty_urgent():
    s = DashboardStats.from_dict({
        "total_clients": 0, "total_domains": 0,
        "healthy": 0, "expiring_soon": 0, "expiring_critical": 0,
        "expired": 0, "error": 0, "unknown": 0,
        "urgent_domains": [],
    })
    assert s.urgent_domains == []


# ── ApiKey ────────────────────────────────────────────────────────────────────

def test_api_key_from_dict():
    k = ApiKey.from_dict(API_KEY_PAYLOAD)
    assert k.id == 5
    assert k.name == "CI Pipeline"
    assert k.key == "ds_abc1xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    assert k.is_active is True
    assert k.last_used_at is None


def test_api_key_no_full_key():
    payload = {**API_KEY_PAYLOAD}
    del payload["key"]
    k = ApiKey.from_dict(payload)
    assert k.key is None


# ── ImportResult ──────────────────────────────────────────────────────────────

def test_import_result_from_dict():
    r = ImportResult.from_dict(IMPORT_RESULT_PAYLOAD)
    assert r.imported == 5
    assert r.skipped == 1
    assert r.errors == []


def test_import_result_with_errors():
    r = ImportResult.from_dict({"imported": 2, "skipped": 0, "errors": ["bad.domain"]})
    assert r.errors == ["bad.domain"]


# ── TeamMember ────────────────────────────────────────────────────────────────

def test_team_member_from_dict():
    m = TeamMember.from_dict(TEAM_MEMBER_PAYLOAD)
    assert m.id == 20
    assert m.email == "bob@example.com"
    assert m.team_role == "admin"


# ── Invitation ────────────────────────────────────────────────────────────────

def test_invitation_from_dict():
    inv = Invitation.from_dict(INVITATION_PAYLOAD)
    assert inv.id == 7
    assert inv.email == "carol@example.com"
    assert inv.role == "viewer"
    assert inv.accepted_at is None
    assert isinstance(inv.expires_at, datetime)


# ── PortalData ────────────────────────────────────────────────────────────────

def test_portal_data_from_dict():
    pd = PortalData.from_dict(PORTAL_DATA_PAYLOAD)
    assert pd.client_name == "Acme Corp"
    assert len(pd.domains) == 1
    dom = pd.domains[0]
    assert dom.domain_name == "example.com"
    assert dom.ssl_status == "valid"
    assert isinstance(dom.ssl_expiry_date, datetime)


# ── StatusPageData ────────────────────────────────────────────────────────────

def test_status_page_data_from_dict():
    sp = StatusPageData.from_dict(STATUS_PAGE_PAYLOAD)
    assert sp.client_name == "Acme Corp"
    assert len(sp.domains) == 1
    dom = sp.domains[0]
    assert dom.security_grade == "A"
    assert dom.safe_browsing_status == "clean"


# ── HealthStatus ──────────────────────────────────────────────────────────────

def test_health_status_from_dict():
    h = HealthStatus.from_dict({"status": "ok"})
    assert h.status == "ok"


def test_health_status_default():
    h = HealthStatus.from_dict({})
    assert h.status == "ok"
