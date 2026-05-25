"""Tests for DashboardResource."""
from __future__ import annotations

import httpx
import pytest

from certwarden.models import DashboardStats
from tests.conftest import DASHBOARD_PAYLOAD


def test_get_dashboard(client, mock_transport):
    mock_transport.get("/api/v1/dashboard").mock(
        return_value=httpx.Response(200, json=DASHBOARD_PAYLOAD)
    )
    stats = client.dashboard.get()
    assert isinstance(stats, DashboardStats)
    assert stats.total_clients == 3
    assert stats.total_domains == 15
    assert stats.healthy == 10
    assert stats.expiring_soon == 3
    assert stats.expiring_critical == 1
    assert stats.expired == 0
    assert stats.error == 1
    assert stats.unknown == 0


def test_get_dashboard_urgent_domains(client, mock_transport):
    mock_transport.get("/api/v1/dashboard").mock(
        return_value=httpx.Response(200, json=DASHBOARD_PAYLOAD)
    )
    stats = client.dashboard.get()
    assert len(stats.urgent_domains) == 1
    ud = stats.urgent_domains[0]
    assert ud.domain_name == "urgent.example.com"
    assert ud.ssl_status == "expiring_critical"
    assert ud.ssl_days_remaining == 3


def test_get_dashboard_no_urgent(client, mock_transport):
    payload = {**DASHBOARD_PAYLOAD, "urgent_domains": []}
    mock_transport.get("/api/v1/dashboard").mock(
        return_value=httpx.Response(200, json=payload)
    )
    stats = client.dashboard.get()
    assert stats.urgent_domains == []


def test_get_dashboard_requires_auth(unauthed_client, mock_transport):
    from certwarden.exceptions import AuthenticationError
    mock_transport.get("/api/v1/dashboard").mock(
        return_value=httpx.Response(401, json={"detail": "Not authenticated"})
    )
    with pytest.raises(AuthenticationError):
        unauthed_client.dashboard.get()
