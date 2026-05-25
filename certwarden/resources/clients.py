"""Clients resource — CRUD, portal tokens, status pages."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from certwarden.models import Client, PortalToken

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class ClientsResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def list(self) -> list[Client]:
        """Return all clients for the authenticated account."""
        return [Client.from_dict(d) for d in self._c.get(self._c._url("/clients"))]

    def get(self, client_id: int) -> Client:
        """Fetch a single client by ID."""
        return Client.from_dict(self._c.get(self._c._url(f"/clients/{client_id}")))

    def create(
        self,
        name: str,
        *,
        contact_email: str | None = None,
        notes: str | None = None,
    ) -> Client:
        """Create a new client."""
        payload: dict[str, Any] = {"name": name}
        if contact_email is not None:
            payload["contact_email"] = contact_email
        if notes is not None:
            payload["notes"] = notes
        return Client.from_dict(self._c.post(self._c._url("/clients"), json=payload))

    def update(
        self,
        client_id: int,
        *,
        name: str | None = None,
        contact_email: str | None = None,
        notes: str | None = None,
    ) -> Client:
        """Partially update a client."""
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if contact_email is not None:
            payload["contact_email"] = contact_email
        if notes is not None:
            payload["notes"] = notes
        return Client.from_dict(
            self._c.patch(self._c._url(f"/clients/{client_id}"), json=payload)
        )

    def delete(self, client_id: int) -> None:
        """Delete a client and all its domains."""
        self._c.delete(self._c._url(f"/clients/{client_id}"))

    # ── Portal (Agency tier) ──────────────────────────────────────────────────

    def create_portal_token(self, client_id: int) -> PortalToken:
        """Generate a magic-link portal token for a client (Agency tier)."""
        data = self._c.post(self._c._url(f"/clients/{client_id}/portal-token"))
        return PortalToken.from_dict(data)

    def delete_portal_token(self, client_id: int) -> None:
        """Revoke the existing portal token for a client (Agency tier)."""
        self._c.delete(self._c._url(f"/clients/{client_id}/portal-token"))

    # ── Status page (Agency tier) ─────────────────────────────────────────────

    def update_status_page(
        self,
        client_id: int,
        *,
        status_page_enabled: bool | None = None,
        status_page_slug: str | None = None,
    ) -> Client:
        """Enable/disable or configure the public status page (Agency tier)."""
        payload: dict[str, Any] = {}
        if status_page_enabled is not None:
            payload["status_page_enabled"] = status_page_enabled
        if status_page_slug is not None:
            payload["status_page_slug"] = status_page_slug
        return Client.from_dict(
            self._c.patch(self._c._url(f"/clients/{client_id}/status-page"), json=payload)
        )
