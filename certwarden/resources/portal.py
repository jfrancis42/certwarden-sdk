"""Portal resource — read a client portal by magic-link token."""
from __future__ import annotations

from typing import TYPE_CHECKING

from certwarden.models import PortalData

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class PortalResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def get(self, token: str) -> PortalData:
        """Fetch the read-only portal view for a client using a magic-link token.

        The token is obtained via
        :meth:`~certwarden.resources.clients.ClientsResource.create_portal_token`.
        Portal endpoints require no authentication — the token IS the credential.

        Args:
            token: The signed portal JWT issued by
                   ``POST /api/v1/clients/{id}/portal-token``.
        """
        return PortalData.from_dict(self._c.get(self._c._url(f"/portal/{token}")))
