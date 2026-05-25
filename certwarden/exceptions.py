"""
Exception hierarchy for the CertWarden Python SDK.
"""
from __future__ import annotations


class CertWardenError(Exception):
    """Base exception for all SDK errors."""

    def __init__(self, message: str, status_code: int | None = None, detail: str | None = None):
        self.status_code = status_code
        self.detail = detail or message
        super().__init__(message)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status_code={self.status_code!r}, detail={self.detail!r})"


class AuthenticationError(CertWardenError):
    """Raised on HTTP 401 — invalid or expired token / credentials."""


class PermissionError(CertWardenError):
    """Raised on HTTP 403 — valid token but insufficient tier or role."""


class NotFoundError(CertWardenError):
    """Raised on HTTP 404 — resource does not exist or is not owned by this account."""


class ValidationError(CertWardenError):
    """Raised on HTTP 422 — request body failed server-side validation."""


class RateLimitError(CertWardenError):
    """Raised on HTTP 429 — too many requests."""


class ServerError(CertWardenError):
    """Raised on HTTP 5xx — unexpected server-side failure."""


class TransportError(CertWardenError):
    """Raised when the HTTP request itself fails (connection error, timeout, etc.)."""

    def __init__(self, message: str, cause: Exception | None = None):
        super().__init__(message, status_code=None)
        self.__cause__ = cause
