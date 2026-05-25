"""Dashboard resource — aggregate stats and urgent domains list."""
from __future__ import annotations

from typing import TYPE_CHECKING

from certwarden.models import DashboardStats

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class DashboardResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def get(self) -> DashboardStats:
        """Return account-wide aggregate statistics and the urgent-domains list."""
        return DashboardStats.from_dict(self._c.get(self._c._url("/dashboard")))
