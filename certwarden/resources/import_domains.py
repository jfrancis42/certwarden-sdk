"""Import resource — bulk domain import from CSV, Cloudflare, Namecheap (Pro/Agency)."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from certwarden.models import ImportResult

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class ImportDomainsResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def from_csv(self, client_id: int, file_path: str | Path) -> ImportResult:
        """Import domains from a CSV file (one domain per row).

        The CSV must contain a ``domain`` column (or be a plain list of hostnames,
        one per line).  Schemes (``https://``) are stripped automatically.
        Duplicates are silently skipped.

        Args:
            client_id: Target client to assign imported domains to.
            file_path: Path to a local CSV file.
        """
        p = Path(file_path)
        with p.open("rb") as fh:
            files = {"file": (p.name, fh, "text/csv")}
            data = self._c.post(
                self._c._url("/import/csv"),
                files=files,
                data={"client_id": str(client_id)},
            )
        return ImportResult.from_dict(data)

    def from_cloudflare(
        self,
        client_id: int,
        api_token: str,
        *,
        zone_id: str | None = None,
    ) -> ImportResult:
        """Import domains from a Cloudflare account using a Zone:Read API token.

        Args:
            client_id: Target client to assign imported domains to.
            api_token: Cloudflare API token (Zone → Zone → Read permission).
            zone_id: Optional.  Import only this zone; defaults to all zones.
        """
        payload: dict = {
            "client_id": client_id,
            "api_token": api_token,
        }
        if zone_id is not None:
            payload["zone_id"] = zone_id
        return ImportResult.from_dict(
            self._c.post(self._c._url("/import/cloudflare"), json=payload)
        )

    def from_namecheap(
        self,
        client_id: int,
        api_key: str,
        api_user: str,
        *,
        client_ip: str | None = None,
    ) -> ImportResult:
        """Import domains registered in a Namecheap account.

        Args:
            client_id: Target client to assign imported domains to.
            api_key: Namecheap API key.
            api_user: Namecheap account username.
            client_ip: Your server's IP (must be whitelisted in Namecheap).
                       Defaults to auto-detection via ``api.ipify.org``.
        """
        payload: dict = {
            "client_id": client_id,
            "api_key": api_key,
            "api_user": api_user,
        }
        if client_ip is not None:
            payload["client_ip"] = client_ip
        return ImportResult.from_dict(
            self._c.post(self._c._url("/import/namecheap"), json=payload)
        )
