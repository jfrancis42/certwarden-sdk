"""
CertWarden Python SDK
=====================

A typed, synchronous Python client for the CertWarden domain and SSL monitoring API.

Quick start::

    from certwarden import CertWardenClient

    cw = CertWardenClient(base_url="https://app.certwarden.com")
    cw.auth.login("you@example.com", "password")

    stats = cw.dashboard.get()
    print(f"{stats.total_domains} domains, {stats.expired} expired")

    for client in cw.clients.list():
        for domain in cw.domains.list(client.id):
            if domain.ssl_status in ("expiring_critical", "expired"):
                print(f"URGENT: {domain.domain_name} SSL {domain.ssl_status}")

"""
from certwarden.client import CertWardenClient
from certwarden.exceptions import (
    CertWardenError,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ServerError,
    TransportError,
)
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
)

__version__ = "0.1.0"
__all__ = [
    # Client
    "CertWardenClient",
    # Exceptions
    "CertWardenError",
    "AuthenticationError",
    "PermissionError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServerError",
    "TransportError",
    # Models
    "User",
    "TokenResponse",
    "Client",
    "PortalToken",
    "Domain",
    "DnsChange",
    "DomainSnapshot",
    "SubdomainResult",
    "UrgentDomain",
    "DashboardStats",
    "ApiKey",
    "ImportResult",
    "TeamMember",
    "Invitation",
    "PortalDomain",
    "PortalData",
    "StatusPageDomain",
    "StatusPageData",
    "HealthStatus",
]
