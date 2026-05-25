"""Auth resource — register, login, /me, profile updates, logo upload."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from certwarden.models import TokenResponse, User

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class AuthResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def register(self, email: str, password: str, name: str | None = None) -> TokenResponse:
        """Create a new account and return a bearer token."""
        payload: dict[str, Any] = {"email": email, "password": password}
        if name is not None:
            payload["name"] = name
        data = self._c.post(self._c._url("/auth/register"), json=payload)
        token = TokenResponse.from_dict(data)
        self._c.set_token(token.access_token)
        return token

    def login(self, email: str, password: str) -> TokenResponse:
        """Login and return a bearer token (also stored in the client)."""
        data = self._c.post(
            self._c._url("/auth/login"),
            data={"username": email, "password": password},
        )
        token = TokenResponse.from_dict(data)
        self._c.set_token(token.access_token)
        return token

    def me(self) -> User:
        """Return the authenticated user's profile."""
        return User.from_dict(self._c.get(self._c._url("/auth/me")))

    def update_me(
        self,
        *,
        name: str | None = None,
        alert_email: str | None = None,
        agency_name: str | None = None,
        accent_color: str | None = None,
        slack_webhook_url: str | None = None,
        webhook_url: str | None = None,
        digest_enabled: bool | None = None,
    ) -> User:
        """Update account settings (only provided fields are changed)."""
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if alert_email is not None:
            payload["alert_email"] = alert_email
        if agency_name is not None:
            payload["agency_name"] = agency_name
        if accent_color is not None:
            payload["accent_color"] = accent_color
        if slack_webhook_url is not None:
            payload["slack_webhook_url"] = slack_webhook_url
        if webhook_url is not None:
            payload["webhook_url"] = webhook_url
        if digest_enabled is not None:
            payload["digest_enabled"] = digest_enabled
        return User.from_dict(self._c.patch(self._c._url("/auth/me"), json=payload))

    def change_password(self, current_password: str, new_password: str) -> None:
        """Change the account password."""
        self._c.post(
            self._c._url("/auth/me/password"),
            json={"current_password": current_password, "new_password": new_password},
        )

    def upload_logo(self, file_path: str | Path) -> User:
        """Upload a PNG/JPEG logo and return the updated profile."""
        p = Path(file_path)
        with p.open("rb") as fh:
            files = {"file": (p.name, fh, "image/png")}
            data = self._c.post(self._c._url("/auth/me/logo"), files=files)
        return User.from_dict(data)

    def delete_logo(self) -> User:
        """Remove the account logo and return the updated profile."""
        return User.from_dict(self._c.delete(self._c._url("/auth/me/logo")))

    def redeem_promo(self, code: str) -> User:
        """Redeem a promotional code to upgrade the account tier.

        Args:
            code: The promo code string (case-insensitive).

        Returns:
            Updated :class:`~certwarden.models.User` with new tier applied.
        """
        return User.from_dict(
            self._c.post(self._c._url("/auth/redeem-promo"), json={"code": code})
        )
