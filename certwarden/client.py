"""
HTTP transport layer for the CertWarden Python SDK.

Handles:
- Bearer token / API key injection
- JSON encoding / decoding
- HTTP → SDK exception mapping
- Optional timeout configuration
"""
from __future__ import annotations

from typing import Any
import httpx

from certwarden.exceptions import (
    AuthenticationError,
    PermissionError,
    NotFoundError,
    ValidationError,
    RateLimitError,
    ServerError,
    TransportError,
)

_DEFAULT_BASE_URL = "https://app.certwarden.com"
_DEFAULT_TIMEOUT = 30.0
_DEFAULT_API_VERSION = "v1"


def _raise_for_status(response: httpx.Response) -> None:
    """Map HTTP error codes to typed SDK exceptions."""
    if response.is_success:
        return

    try:
        body = response.json()
        detail = body.get("detail") or str(body)
    except Exception:
        detail = response.text or f"HTTP {response.status_code}"

    code = response.status_code
    msg = f"HTTP {code}: {detail}"

    if code == 401:
        raise AuthenticationError(msg, status_code=code, detail=detail)
    if code == 403:
        raise PermissionError(msg, status_code=code, detail=detail)
    if code == 404:
        raise NotFoundError(msg, status_code=code, detail=detail)
    if code == 422:
        raise ValidationError(msg, status_code=code, detail=detail)
    if code == 429:
        raise RateLimitError(msg, status_code=code, detail=detail)
    if code >= 500:
        raise ServerError(msg, status_code=code, detail=detail)

    # Anything else (4xx not listed above)
    from certwarden.exceptions import CertWardenError
    raise CertWardenError(msg, status_code=code, detail=detail)


class CertWardenClient:
    """
    Synchronous HTTP client for the CertWarden API.

    Usage::

        from certwarden import CertWardenClient

        # Authenticate with JWT (recommended for scripts)
        cw = CertWardenClient(base_url="https://app.certwarden.com")
        token = cw.auth.login("me@example.com", "s3cret")
        # The client auto-stores the returned token; subsequent calls are authenticated.

        # Or start with a pre-existing API key (Pro/Agency feature)
        cw = CertWardenClient(
            base_url="https://app.certwarden.com",
            api_key="ds_xxxxxxxxxxxx",
        )
    """

    def __init__(
        self,
        base_url: str = _DEFAULT_BASE_URL,
        api_key: str | None = None,
        token: str | None = None,
        timeout: float = _DEFAULT_TIMEOUT,
        api_version: str = _DEFAULT_API_VERSION,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._token: str | None = token or api_key
        # Versioned API prefix — all resource paths are built relative to this
        self._api_prefix = f"/api/{api_version}"

        self._http = httpx.Client(
            base_url=self._base_url,
            timeout=self._timeout,
            follow_redirects=True,
        )

        # Lazy-init resource handles — imported here to avoid circular imports
        self._auth: Any = None
        self._clients: Any = None
        self._domains: Any = None
        self._dashboard: Any = None
        self._api_keys: Any = None
        self._import_domains: Any = None
        self._team: Any = None
        self._portal: Any = None
        self._status: Any = None
        self._reports: Any = None

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _headers(self) -> dict[str, str]:
        headers: dict[str, str] = {"Accept": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json: Any = None,
        data: dict | None = None,
        files: dict | None = None,
        content: bytes | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> Any:
        """Execute an HTTP request and return the parsed JSON body (or raw bytes)."""
        headers = self._headers()
        if extra_headers:
            headers.update(extra_headers)

        # Don't set Content-Type when sending multipart — httpx sets it with boundary
        if json is not None and not files:
            headers["Content-Type"] = "application/json"

        try:
            response = self._http.request(
                method,
                path,
                headers=headers,
                params=params,
                json=json,
                data=data,
                files=files,
                content=content,
            )
        except httpx.TransportError as exc:
            raise TransportError(str(exc), cause=exc) from exc

        _raise_for_status(response)

        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            return response.json()
        return response.content  # bytes for binary responses (e.g. PDF)

    def get(self, path: str, *, params: dict | None = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, *, json: Any = None, data: dict | None = None,
             files: dict | None = None) -> Any:
        return self._request("POST", path, json=json, data=data, files=files)

    def patch(self, path: str, *, json: Any = None) -> Any:
        return self._request("PATCH", path, json=json)

    def put(self, path: str, *, json: Any = None) -> Any:
        return self._request("PUT", path, json=json)

    def delete(self, path: str) -> Any:
        return self._request("DELETE", path)

    def set_token(self, token: str) -> None:
        """Update the bearer token (called automatically after login)."""
        self._token = token

    def _url(self, path: str) -> str:
        """Build a versioned API path: ``/api/v1<path>``."""
        return f"{self._api_prefix}{path}"

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._http.close()

    def __enter__(self) -> "CertWardenClient":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    # ── Resource accessors ────────────────────────────────────────────────────

    @property
    def auth(self):
        if self._auth is None:
            from certwarden.resources.auth import AuthResource
            self._auth = AuthResource(self)
        return self._auth

    @property
    def clients(self):
        if self._clients is None:
            from certwarden.resources.clients import ClientsResource
            self._clients = ClientsResource(self)
        return self._clients

    @property
    def domains(self):
        if self._domains is None:
            from certwarden.resources.domains import DomainsResource
            self._domains = DomainsResource(self)
        return self._domains

    @property
    def dashboard(self):
        if self._dashboard is None:
            from certwarden.resources.dashboard import DashboardResource
            self._dashboard = DashboardResource(self)
        return self._dashboard

    @property
    def api_keys(self):
        if self._api_keys is None:
            from certwarden.resources.api_keys import ApiKeysResource
            self._api_keys = ApiKeysResource(self)
        return self._api_keys

    @property
    def import_domains(self):
        if self._import_domains is None:
            from certwarden.resources.import_domains import ImportDomainsResource
            self._import_domains = ImportDomainsResource(self)
        return self._import_domains

    @property
    def team(self):
        if self._team is None:
            from certwarden.resources.team import TeamResource
            self._team = TeamResource(self)
        return self._team

    @property
    def portal(self):
        if self._portal is None:
            from certwarden.resources.portal import PortalResource
            self._portal = PortalResource(self)
        return self._portal

    @property
    def status(self):
        if self._status is None:
            from certwarden.resources.status import StatusResource
            self._status = StatusResource(self)
        return self._status

    @property
    def reports(self):
        if self._reports is None:
            from certwarden.resources.reports import ReportsResource
            self._reports = ReportsResource(self)
        return self._reports
