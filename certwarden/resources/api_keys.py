"""API Keys resource — create, list, deactivate (Pro/Agency tier)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from certwarden.models import ApiKey

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class ApiKeysResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def list(self) -> list[ApiKey]:
        """Return all API keys for the account."""
        return [ApiKey.from_dict(d) for d in self._c.get(self._c._url("/api-keys"))]

    def create(self, name: str) -> ApiKey:
        """Create a new API key.

        .. warning::
            The full key value (``key`` field) is **only returned once** at creation
            time.  Store it securely immediately — it cannot be retrieved again.
        """
        return ApiKey.from_dict(
            self._c.post(self._c._url("/api-keys"), json={"name": name})
        )

    def delete(self, key_id: int) -> None:
        """Permanently delete (deactivate) an API key."""
        self._c.delete(self._c._url(f"/api-keys/{key_id}"))
