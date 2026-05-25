"""Tests for ReportsResource."""
from __future__ import annotations

import tempfile
from pathlib import Path

import httpx
import pytest


PDF_BYTES = b"%PDF-1.4 1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF"


def test_download_report_returns_bytes(client, mock_transport):
    mock_transport.get("/api/v1/reports/10").mock(
        return_value=httpx.Response(
            200,
            content=PDF_BYTES,
            headers={"content-type": "application/pdf"},
        )
    )
    pdf = client.reports.download(10)
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")


def test_download_report_saves_to_file(client, mock_transport):
    mock_transport.get("/api/v1/reports/10").mock(
        return_value=httpx.Response(
            200,
            content=PDF_BYTES,
            headers={"content-type": "application/pdf"},
        )
    )
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        tmp_path = f.name

    try:
        pdf = client.reports.download(10, save_path=tmp_path)
        assert pdf == PDF_BYTES
        assert Path(tmp_path).read_bytes() == PDF_BYTES
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def test_download_report_not_found(client, mock_transport):
    from certwarden.exceptions import NotFoundError
    mock_transport.get("/api/v1/reports/999").mock(
        return_value=httpx.Response(404, json={"detail": "Client not found"})
    )
    with pytest.raises(NotFoundError):
        client.reports.download(999)


def test_download_report_server_error(client, mock_transport):
    from certwarden.exceptions import ServerError
    mock_transport.get("/api/v1/reports/10").mock(
        return_value=httpx.Response(500, json={"detail": "PDF generation failed"})
    )
    with pytest.raises(ServerError):
        client.reports.download(10)
