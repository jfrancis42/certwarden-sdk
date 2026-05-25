"""Domains resource — CRUD, check trigger, DNS log, history, subdomains."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from certwarden.models import Domain, DnsChange, DomainSnapshot, SubdomainResult

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class DomainsResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def list(self, client_id: int) -> list[Domain]:
        """Return all domains for a client."""
        return [
            Domain.from_dict(d)
            for d in self._c.get(self._c._url(f"/clients/{client_id}/domains"))
        ]

    def list_all(self) -> list[Domain]:
        """Return every domain across all clients (account-wide)."""
        return [Domain.from_dict(d) for d in self._c.get(self._c._url("/domains"))]

    def get(self, domain_id: int) -> Domain:
        """Fetch a single domain by ID."""
        return Domain.from_dict(self._c.get(self._c._url(f"/domains/{domain_id}")))

    def create(
        self,
        client_id: int,
        domain_name: str,
        *,
        notes: str | None = None,
    ) -> Domain:
        """Add a domain and trigger an immediate background check."""
        payload: dict[str, Any] = {
            "domain_name": domain_name,
            "client_id": client_id,
        }
        if notes is not None:
            payload["notes"] = notes
        return Domain.from_dict(self._c.post(self._c._url("/domains"), json=payload))

    def update(
        self,
        domain_id: int,
        *,
        notes: str | None = None,
    ) -> Domain:
        """Update domain metadata."""
        payload: dict[str, Any] = {}
        if notes is not None:
            payload["notes"] = notes
        return Domain.from_dict(
            self._c.patch(self._c._url(f"/domains/{domain_id}"), json=payload)
        )

    def delete(self, domain_id: int) -> None:
        """Delete a domain and all associated check data."""
        self._c.delete(self._c._url(f"/domains/{domain_id}"))

    def trigger_check(self, domain_id: int) -> Domain:
        """Manually trigger a fresh check for a domain."""
        return Domain.from_dict(self._c.post(self._c._url(f"/domains/{domain_id}/check")))

    def get_dns_changes(self, domain_id: int) -> list[DnsChange]:
        """Return the DNS change log for a domain."""
        return [
            DnsChange.from_dict(d)
            for d in self._c.get(self._c._url(f"/domains/{domain_id}/dns-changes"))
        ]

    def get_history(self, domain_id: int, *, days: int = 90) -> list[DomainSnapshot]:
        """Return historical snapshots for trend charts (Pro/Agency tier).

        Args:
            domain_id: Target domain.
            days: Look-back window (30 / 90 / 180 / 365).
        """
        return [
            DomainSnapshot.from_dict(d)
            for d in self._c.get(
                self._c._url(f"/domains/{domain_id}/history"),
                params={"days": days},
            )
        ]

    def get_subdomains(self, domain_id: int) -> SubdomainResult:
        """Return the subdomain discovery results for a domain."""
        return SubdomainResult.from_dict(
            self._c.get(self._c._url(f"/domains/{domain_id}/subdomains"))
        )
