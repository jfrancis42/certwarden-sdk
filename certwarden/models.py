"""
Typed dataclasses representing all CertWarden API response objects.

All datetime fields are converted from ISO-8601 strings to ``datetime`` objects
(timezone-aware where the server provides timezone info).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
import re


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _dt(value: str | None) -> datetime | None:
    """Parse an ISO-8601 datetime string, returning None for null/missing."""
    if value is None:
        return None
    # Python's fromisoformat doesn't handle the trailing 'Z' before 3.11
    value = re.sub(r"Z$", "+00:00", value)
    return datetime.fromisoformat(value)


def _list_of(cls, items: list[dict] | None) -> list:
    if not items:
        return []
    return [cls.from_dict(i) for i in items]


# ─── Auth / Account ───────────────────────────────────────────────────────────

@dataclass
class User:
    """Authenticated account details (GET /api/auth/me)."""
    id: int
    email: str
    name: str | None
    tier: str                        # "free" | "pro" | "agency"
    agency_name: str | None
    logo_path: str | None
    accent_color: str
    alert_email: str | None
    slack_webhook_url: str | None
    webhook_url: str | None
    digest_enabled: bool
    team_owner_id: int | None
    team_role: str
    created_at: datetime | None

    @classmethod
    def from_dict(cls, d: dict) -> "User":
        return cls(
            id=d["id"],
            email=d["email"],
            name=d.get("name"),
            tier=d.get("tier", "free"),
            agency_name=d.get("agency_name"),
            logo_path=d.get("logo_path"),
            accent_color=d.get("accent_color", "#64748b"),
            alert_email=d.get("alert_email"),
            slack_webhook_url=d.get("slack_webhook_url"),
            webhook_url=d.get("webhook_url"),
            digest_enabled=d.get("digest_enabled", False),
            team_owner_id=d.get("team_owner_id"),
            team_role=d.get("team_role", "owner"),
            created_at=_dt(d.get("created_at")),
        )


@dataclass
class TokenResponse:
    """Bearer token returned on login/register."""
    access_token: str
    token_type: str = "bearer"

    @classmethod
    def from_dict(cls, d: dict) -> "TokenResponse":
        return cls(
            access_token=d["access_token"],
            token_type=d.get("token_type", "bearer"),
        )


# ─── Clients ──────────────────────────────────────────────────────────────────

@dataclass
class Client:
    """A monitored client / customer account."""
    id: int
    name: str
    contact_email: str | None
    notes: str | None
    created_at: datetime | None
    domain_count: int = 0
    healthy_count: int = 0
    expiring_soon_count: int = 0
    critical_count: int = 0
    expired_count: int = 0
    error_count: int = 0
    unknown_count: int = 0
    status_page_enabled: bool = False
    status_page_slug: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "Client":
        return cls(
            id=d["id"],
            name=d["name"],
            contact_email=d.get("contact_email"),
            notes=d.get("notes"),
            created_at=_dt(d.get("created_at")),
            domain_count=d.get("domain_count", 0),
            healthy_count=d.get("healthy_count", 0),
            expiring_soon_count=d.get("expiring_soon_count", 0),
            critical_count=d.get("critical_count", 0),
            expired_count=d.get("expired_count", 0),
            error_count=d.get("error_count", 0),
            unknown_count=d.get("unknown_count", 0),
            status_page_enabled=d.get("status_page_enabled", False),
            status_page_slug=d.get("status_page_slug"),
        )


@dataclass
class PortalToken:
    """Portal magic-link token details."""
    token: str
    expires_at: datetime | None
    portal_url: str

    @classmethod
    def from_dict(cls, d: dict) -> "PortalToken":
        return cls(
            token=d["token"],
            expires_at=_dt(d.get("expires_at")),
            portal_url=d["portal_url"],
        )


# ─── Domains ──────────────────────────────────────────────────────────────────

@dataclass
class Domain:
    """Full domain check results."""
    id: int
    domain_name: str
    client_id: int
    notes: str | None
    created_at: datetime | None
    overall_status: str

    # SSL
    ssl_expiry_date: datetime | None = None
    ssl_days_remaining: int | None = None
    ssl_status: str = "unknown"
    ssl_issuer: str | None = None
    ssl_checked_at: datetime | None = None
    ssl_error: str | None = None

    # Registration
    reg_expiry_date: datetime | None = None
    reg_days_remaining: int | None = None
    reg_status: str = "unknown"
    reg_registrar: str | None = None
    reg_checked_at: datetime | None = None
    reg_error: str | None = None

    # DNS
    dns_status: str = "unknown"
    dns_checked_at: datetime | None = None
    dns_changed_at: datetime | None = None
    dns_error: str | None = None

    # WHOIS
    whois_registrant: str | None = None
    whois_nameservers: list[str] | None = None
    whois_changed_at: datetime | None = None

    # Email security
    spf_status: str = "unknown"
    spf_record: str | None = None
    dkim_status: str = "unknown"
    dmarc_status: str = "unknown"
    dmarc_record: str | None = None
    email_sec_checked_at: datetime | None = None

    # Blacklist
    blacklist_status: str = "unknown"
    blacklist_listed_on: list[str] | None = None
    blacklist_checked_at: datetime | None = None

    # HTTP
    https_redirect_status: str = "unknown"
    https_redirect_checked_at: datetime | None = None
    hsts_status: str = "unknown"
    xfo_status: str = "unknown"
    xcto_status: str = "unknown"
    sec_headers_checked_at: datetime | None = None

    # Safe Browsing
    safe_browsing_status: str = "unknown"
    safe_browsing_threats: list[str] | None = None
    safe_browsing_checked_at: datetime | None = None

    # TLS
    tls_version: str | None = None
    tls_weak: bool | None = None

    # MX
    mx_status: str = "unknown"
    mx_records: list[dict] | None = None
    mx_checked_at: datetime | None = None

    # Robots.txt
    robots_txt_status: str = "unknown"
    robots_txt_hash: str | None = None
    robots_txt_changed_at: datetime | None = None
    robots_txt_checked_at: datetime | None = None

    # CAA
    caa_status: str = "unknown"
    caa_issuers: list[str] | None = None
    caa_checked_at: datetime | None = None

    # DNSSEC
    dnssec_status: str = "unknown"
    dnssec_checked_at: datetime | None = None

    # Lookalike
    lookalike_status: str = "unknown"
    lookalike_domains: list[str] | None = None
    lookalike_checked_at: datetime | None = None

    # Security grade
    security_grade: str | None = None

    # CMS
    cms_type: str | None = None
    cms_version: str | None = None
    cms_vuln_status: str | None = None
    cms_checked_at: datetime | None = None

    # Subdomains
    subdomains: list[str] | None = None
    subdomains_checked_at: datetime | None = None

    @classmethod
    def from_dict(cls, d: dict) -> "Domain":
        return cls(
            id=d["id"],
            domain_name=d["domain_name"],
            client_id=d["client_id"],
            notes=d.get("notes"),
            created_at=_dt(d.get("created_at")),
            overall_status=d.get("overall_status", "unknown"),

            ssl_expiry_date=_dt(d.get("ssl_expiry_date")),
            ssl_days_remaining=d.get("ssl_days_remaining"),
            ssl_status=d.get("ssl_status", "unknown"),
            ssl_issuer=d.get("ssl_issuer"),
            ssl_checked_at=_dt(d.get("ssl_checked_at")),
            ssl_error=d.get("ssl_error"),

            reg_expiry_date=_dt(d.get("reg_expiry_date")),
            reg_days_remaining=d.get("reg_days_remaining"),
            reg_status=d.get("reg_status", "unknown"),
            reg_registrar=d.get("reg_registrar"),
            reg_checked_at=_dt(d.get("reg_checked_at")),
            reg_error=d.get("reg_error"),

            dns_status=d.get("dns_status", "unknown"),
            dns_checked_at=_dt(d.get("dns_checked_at")),
            dns_changed_at=_dt(d.get("dns_changed_at")),
            dns_error=d.get("dns_error"),

            whois_registrant=d.get("whois_registrant"),
            whois_nameservers=d.get("whois_nameservers"),
            whois_changed_at=_dt(d.get("whois_changed_at")),

            spf_status=d.get("spf_status", "unknown"),
            spf_record=d.get("spf_record"),
            dkim_status=d.get("dkim_status", "unknown"),
            dmarc_status=d.get("dmarc_status", "unknown"),
            dmarc_record=d.get("dmarc_record"),
            email_sec_checked_at=_dt(d.get("email_sec_checked_at")),

            blacklist_status=d.get("blacklist_status", "unknown"),
            blacklist_listed_on=d.get("blacklist_listed_on"),
            blacklist_checked_at=_dt(d.get("blacklist_checked_at")),

            https_redirect_status=d.get("https_redirect_status", "unknown"),
            https_redirect_checked_at=_dt(d.get("https_redirect_checked_at")),
            hsts_status=d.get("hsts_status", "unknown"),
            xfo_status=d.get("xfo_status", "unknown"),
            xcto_status=d.get("xcto_status", "unknown"),
            sec_headers_checked_at=_dt(d.get("sec_headers_checked_at")),

            safe_browsing_status=d.get("safe_browsing_status", "unknown"),
            safe_browsing_threats=d.get("safe_browsing_threats"),
            safe_browsing_checked_at=_dt(d.get("safe_browsing_checked_at")),

            tls_version=d.get("tls_version"),
            tls_weak=d.get("tls_weak"),

            mx_status=d.get("mx_status", "unknown"),
            mx_records=d.get("mx_records"),
            mx_checked_at=_dt(d.get("mx_checked_at")),

            robots_txt_status=d.get("robots_txt_status", "unknown"),
            robots_txt_hash=d.get("robots_txt_hash"),
            robots_txt_changed_at=_dt(d.get("robots_txt_changed_at")),
            robots_txt_checked_at=_dt(d.get("robots_txt_checked_at")),

            caa_status=d.get("caa_status", "unknown"),
            caa_issuers=d.get("caa_issuers"),
            caa_checked_at=_dt(d.get("caa_checked_at")),

            dnssec_status=d.get("dnssec_status", "unknown"),
            dnssec_checked_at=_dt(d.get("dnssec_checked_at")),

            lookalike_status=d.get("lookalike_status", "unknown"),
            lookalike_domains=d.get("lookalike_domains"),
            lookalike_checked_at=_dt(d.get("lookalike_checked_at")),

            security_grade=d.get("security_grade"),

            cms_type=d.get("cms_type"),
            cms_version=d.get("cms_version"),
            cms_vuln_status=d.get("cms_vuln_status"),
            cms_checked_at=_dt(d.get("cms_checked_at")),

            subdomains=d.get("subdomains"),
            subdomains_checked_at=_dt(d.get("subdomains_checked_at")),
        )


@dataclass
class DnsChange:
    """A detected DNS record change."""
    id: int
    detected_at: datetime | None
    summary: str
    old_snapshot: dict[str, list[str]] | None
    new_snapshot: dict[str, list[str]] | None

    @classmethod
    def from_dict(cls, d: dict) -> "DnsChange":
        return cls(
            id=d["id"],
            detected_at=_dt(d.get("detected_at")),
            summary=d.get("summary", ""),
            old_snapshot=d.get("old_snapshot"),
            new_snapshot=d.get("new_snapshot"),
        )


@dataclass
class DomainSnapshot:
    """Historical check snapshot for trend charts."""
    id: int
    domain_id: int
    snapshot_at: datetime | None
    ssl_days_remaining: int | None
    reg_days_remaining: int | None
    overall_status: str
    ssl_status: str
    reg_status: str
    security_grade: str | None

    @classmethod
    def from_dict(cls, d: dict) -> "DomainSnapshot":
        return cls(
            id=d["id"],
            domain_id=d["domain_id"],
            snapshot_at=_dt(d.get("snapshot_at")),
            ssl_days_remaining=d.get("ssl_days_remaining"),
            reg_days_remaining=d.get("reg_days_remaining"),
            overall_status=d.get("overall_status", "unknown"),
            ssl_status=d.get("ssl_status", "unknown"),
            reg_status=d.get("reg_status", "unknown"),
            security_grade=d.get("security_grade"),
        )


@dataclass
class SubdomainResult:
    """Subdomain discovery results for a domain."""
    domain_name: str
    subdomains: list[str]
    checked_at: datetime | None

    @classmethod
    def from_dict(cls, d: dict) -> "SubdomainResult":
        return cls(
            domain_name=d["domain_name"],
            subdomains=d.get("subdomains") or [],
            checked_at=_dt(d.get("checked_at")),
        )


# ─── Dashboard ────────────────────────────────────────────────────────────────

@dataclass
class UrgentDomain:
    """Summary of an urgently expiring or problem domain."""
    id: int
    domain_name: str
    client_id: int
    overall_status: str
    ssl_days_remaining: int | None
    ssl_status: str
    reg_days_remaining: int | None
    reg_status: str

    @classmethod
    def from_dict(cls, d: dict) -> "UrgentDomain":
        return cls(
            id=d["id"],
            domain_name=d["domain_name"],
            client_id=d["client_id"],
            overall_status=d.get("overall_status", "unknown"),
            ssl_days_remaining=d.get("ssl_days_remaining"),
            ssl_status=d.get("ssl_status", "unknown"),
            reg_days_remaining=d.get("reg_days_remaining"),
            reg_status=d.get("reg_status", "unknown"),
        )


@dataclass
class DashboardStats:
    """Account-wide aggregate statistics."""
    total_clients: int
    total_domains: int
    healthy: int
    expiring_soon: int
    expiring_critical: int
    expired: int
    error: int
    unknown: int
    urgent_domains: list[UrgentDomain]

    @classmethod
    def from_dict(cls, d: dict) -> "DashboardStats":
        return cls(
            total_clients=d.get("total_clients", 0),
            total_domains=d.get("total_domains", 0),
            healthy=d.get("healthy", 0),
            expiring_soon=d.get("expiring_soon", 0),
            expiring_critical=d.get("expiring_critical", 0),
            expired=d.get("expired", 0),
            error=d.get("error", 0),
            unknown=d.get("unknown", 0),
            urgent_domains=_list_of(UrgentDomain, d.get("urgent_domains")),
        )


# ─── API Keys ─────────────────────────────────────────────────────────────────

@dataclass
class ApiKey:
    """An API key (full key is only shown at creation)."""
    id: int
    name: str
    key_prefix: str
    is_active: bool
    created_at: datetime | None
    last_used_at: datetime | None
    key: str | None = None   # only present in ApiKeyCreated

    @classmethod
    def from_dict(cls, d: dict) -> "ApiKey":
        return cls(
            id=d["id"],
            name=d["name"],
            key_prefix=d["key_prefix"],
            is_active=d.get("is_active", True),
            created_at=_dt(d.get("created_at")),
            last_used_at=_dt(d.get("last_used_at")),
            key=d.get("key"),
        )


# ─── Import ───────────────────────────────────────────────────────────────────

@dataclass
class ImportResult:
    """Result of a bulk domain import operation."""
    imported: int
    skipped: int
    errors: list[str]

    @classmethod
    def from_dict(cls, d: dict) -> "ImportResult":
        return cls(
            imported=d.get("imported", 0),
            skipped=d.get("skipped", 0),
            errors=d.get("errors") or [],
        )


# ─── Team ─────────────────────────────────────────────────────────────────────

@dataclass
class TeamMember:
    """A team member on an Agency account."""
    id: int
    email: str
    name: str | None
    team_role: str
    created_at: datetime | None

    @classmethod
    def from_dict(cls, d: dict) -> "TeamMember":
        return cls(
            id=d["id"],
            email=d["email"],
            name=d.get("name"),
            team_role=d.get("team_role", "viewer"),
            created_at=_dt(d.get("created_at")),
        )


@dataclass
class Invitation:
    """A pending team invitation."""
    id: int
    email: str
    role: str
    expires_at: datetime | None
    accepted_at: datetime | None
    created_at: datetime | None

    @classmethod
    def from_dict(cls, d: dict) -> "Invitation":
        return cls(
            id=d["id"],
            email=d["email"],
            role=d.get("role", "viewer"),
            expires_at=_dt(d.get("expires_at")),
            accepted_at=_dt(d.get("accepted_at")),
            created_at=_dt(d.get("created_at")),
        )


# ─── Portal ───────────────────────────────────────────────────────────────────

@dataclass
class PortalDomain:
    """Domain visible in a client portal (read-only, limited fields)."""
    id: int
    domain_name: str
    overall_status: str
    ssl_status: str
    ssl_expiry_date: datetime | None
    ssl_days_remaining: int | None
    ssl_issuer: str | None
    reg_status: str
    reg_expiry_date: datetime | None
    reg_days_remaining: int | None
    reg_registrar: str | None
    dns_status: str
    dns_changed_at: datetime | None
    spf_status: str
    dkim_status: str
    dmarc_status: str
    blacklist_status: str
    blacklist_listed_on: list[str] | None

    @classmethod
    def from_dict(cls, d: dict) -> "PortalDomain":
        return cls(
            id=d["id"],
            domain_name=d["domain_name"],
            overall_status=d.get("overall_status", "unknown"),
            ssl_status=d.get("ssl_status", "unknown"),
            ssl_expiry_date=_dt(d.get("ssl_expiry_date")),
            ssl_days_remaining=d.get("ssl_days_remaining"),
            ssl_issuer=d.get("ssl_issuer"),
            reg_status=d.get("reg_status", "unknown"),
            reg_expiry_date=_dt(d.get("reg_expiry_date")),
            reg_days_remaining=d.get("reg_days_remaining"),
            reg_registrar=d.get("reg_registrar"),
            dns_status=d.get("dns_status", "unknown"),
            dns_changed_at=_dt(d.get("dns_changed_at")),
            spf_status=d.get("spf_status", "unknown"),
            dkim_status=d.get("dkim_status", "unknown"),
            dmarc_status=d.get("dmarc_status", "unknown"),
            blacklist_status=d.get("blacklist_status", "unknown"),
            blacklist_listed_on=d.get("blacklist_listed_on"),
        )


@dataclass
class PortalData:
    """Client portal data (agency branding + domain list)."""
    client_name: str
    agency_name: str | None
    accent_color: str
    logo_path: str | None
    domains: list[PortalDomain]

    @classmethod
    def from_dict(cls, d: dict) -> "PortalData":
        return cls(
            client_name=d["client_name"],
            agency_name=d.get("agency_name"),
            accent_color=d.get("accent_color", "#64748b"),
            logo_path=d.get("logo_path"),
            domains=_list_of(PortalDomain, d.get("domains")),
        )


# ─── Status Page ──────────────────────────────────────────────────────────────

@dataclass
class StatusPageDomain:
    """Domain entry on a public status page."""
    domain_name: str
    overall_status: str
    ssl_status: str
    ssl_days_remaining: int | None
    reg_status: str
    reg_days_remaining: int | None
    security_grade: str | None
    spf_status: str
    dkim_status: str
    dmarc_status: str
    blacklist_status: str
    safe_browsing_status: str

    @classmethod
    def from_dict(cls, d: dict) -> "StatusPageDomain":
        return cls(
            domain_name=d["domain_name"],
            overall_status=d.get("overall_status", "unknown"),
            ssl_status=d.get("ssl_status", "unknown"),
            ssl_days_remaining=d.get("ssl_days_remaining"),
            reg_status=d.get("reg_status", "unknown"),
            reg_days_remaining=d.get("reg_days_remaining"),
            security_grade=d.get("security_grade"),
            spf_status=d.get("spf_status", "unknown"),
            dkim_status=d.get("dkim_status", "unknown"),
            dmarc_status=d.get("dmarc_status", "unknown"),
            blacklist_status=d.get("blacklist_status", "unknown"),
            safe_browsing_status=d.get("safe_browsing_status", "unknown"),
        )


@dataclass
class StatusPageData:
    """Public status page data."""
    client_name: str
    agency_name: str | None
    accent_color: str
    logo_path: str | None
    domains: list[StatusPageDomain]

    @classmethod
    def from_dict(cls, d: dict) -> "StatusPageData":
        return cls(
            client_name=d["client_name"],
            agency_name=d.get("agency_name"),
            accent_color=d.get("accent_color", "#64748b"),
            logo_path=d.get("logo_path"),
            domains=_list_of(StatusPageDomain, d.get("domains")),
        )


# ─── Misc ─────────────────────────────────────────────────────────────────────

@dataclass
class HealthStatus:
    status: str

    @classmethod
    def from_dict(cls, d: dict) -> "HealthStatus":
        return cls(status=d.get("status", "ok"))
