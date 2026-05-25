"""Reports resource — download branded PDF reports."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class ReportsResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def download(self, client_id: int, save_path: str | Path | None = None) -> bytes:
        """Download a PDF report for a client.

        The PDF is generated on-demand by the server using WeasyPrint.
        Pro/Agency accounts get a branded report with logo and accent color.
        Free accounts get a watermarked report.

        Args:
            client_id: The client to generate the report for.
            save_path: Optional file path to write the PDF to.  If ``None``,
                       the raw PDF bytes are returned without saving.

        Returns:
            The raw PDF bytes.
        """
        pdf_bytes: bytes = self._c._request(
            "GET",
            self._c._url(f"/reports/{client_id}"),
            extra_headers={"Accept": "application/pdf"},
        )
        if save_path is not None:
            Path(save_path).write_bytes(pdf_bytes)
        return pdf_bytes
