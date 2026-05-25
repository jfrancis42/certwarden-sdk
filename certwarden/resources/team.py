"""Team resource — member management and invitation flow (Agency tier)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from certwarden.models import TeamMember, Invitation

if TYPE_CHECKING:
    from certwarden.client import CertWardenClient


class TeamResource:
    def __init__(self, client: "CertWardenClient") -> None:
        self._c = client

    def list_members(self) -> list[TeamMember]:
        """Return all team members on the account."""
        return [
            TeamMember.from_dict(d)
            for d in self._c.get(self._c._url("/team/members"))
        ]

    def update_member_role(self, member_id: int, role: str) -> TeamMember:
        """Change a member's role (``admin`` or ``viewer``).

        Args:
            member_id: The member's user ID.
            role: ``"admin"`` (read/write) or ``"viewer"`` (read-only).
        """
        return TeamMember.from_dict(
            self._c.patch(
                self._c._url(f"/team/members/{member_id}"),
                json={"role": role},
            )
        )

    def remove_member(self, member_id: int) -> None:
        """Remove a member from the team."""
        self._c.delete(self._c._url(f"/team/members/{member_id}"))

    def invite(self, email: str, role: str = "viewer") -> Invitation:
        """Send a team invitation email.

        Args:
            email: Invitee's email address.
            role: ``"admin"`` or ``"viewer"`` (default).
        """
        return Invitation.from_dict(
            self._c.post(
                self._c._url("/team/invite"),
                json={"email": email, "role": role},
            )
        )

    def list_invitations(self) -> list[Invitation]:
        """Return all pending (unaccepted, unexpired) invitations."""
        return [
            Invitation.from_dict(d)
            for d in self._c.get(self._c._url("/team/invitations"))
        ]

    def revoke_invitation(self, invitation_id: int) -> None:
        """Cancel a pending invitation."""
        self._c.delete(self._c._url(f"/team/invitations/{invitation_id}"))
