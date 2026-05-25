"""Status resource — public white-label status page (no auth required)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from certwarden.models import StatusPageData

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class StatusResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def get(self, slug: str) -> StatusPageData:
        """Fetch the public status page for a client.

        This endpoint requires no authentication.  It is public and accessible
        to anyone who knows the slug.

        Args:
            slug: The URL-friendly identifier configured via
                :meth:`~certwarden.resources.clients.ClientsResource.update_status_page`.
        """
        return StatusPageData.from_dict(self._c.get(self._c._url(f"/status/{slug}")))
