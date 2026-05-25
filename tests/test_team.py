"""Tests for TeamResource."""
from __future__ import annotations

import json
import httpx
import pytest

from certwarden.models import TeamMember, Invitation
from tests.conftest import TEAM_MEMBER_PAYLOAD, INVITATION_PAYLOAD


def test_list_members(client, mock_transport):
    mock_transport.get("/api/v1/team/members").mock(
        return_value=httpx.Response(200, json=[TEAM_MEMBER_PAYLOAD])
    )
    members = client.team.list_members()
    assert len(members) == 1
    assert isinstance(members[0], TeamMember)
    assert members[0].email == "bob@example.com"


def test_update_member_role(client, mock_transport):
    updated = {**TEAM_MEMBER_PAYLOAD, "team_role": "viewer"}
    mock_transport.patch("/api/v1/team/members/20").mock(
        return_value=httpx.Response(200, json=updated)
    )
    m = client.team.update_member_role(20, "viewer")
    assert m.team_role == "viewer"
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["role"] == "viewer"


def test_remove_member(client, mock_transport):
    mock_transport.delete("/api/v1/team/members/20").mock(
        return_value=httpx.Response(204)
    )
    client.team.remove_member(20)  # Should not raise


def test_invite_member(client, mock_transport):
    mock_transport.post("/api/v1/team/invite").mock(
        return_value=httpx.Response(201, json=INVITATION_PAYLOAD)
    )
    inv = client.team.invite("carol@example.com", "viewer")
    assert isinstance(inv, Invitation)
    assert inv.email == "carol@example.com"
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["email"] == "carol@example.com"
    assert req_body["role"] == "viewer"


def test_invite_default_role_viewer(client, mock_transport):
    mock_transport.post("/api/v1/team/invite").mock(
        return_value=httpx.Response(201, json=INVITATION_PAYLOAD)
    )
    client.team.invite("carol@example.com")
    req_body = json.loads(mock_transport.calls.last.request.content)
    assert req_body["role"] == "viewer"


def test_list_invitations(client, mock_transport):
    mock_transport.get("/api/v1/team/invitations").mock(
        return_value=httpx.Response(200, json=[INVITATION_PAYLOAD])
    )
    invs = client.team.list_invitations()
    assert len(invs) == 1
    assert isinstance(invs[0], Invitation)
    assert invs[0].accepted_at is None


def test_revoke_invitation(client, mock_transport):
    mock_transport.delete("/api/v1/team/invitations/7").mock(
        return_value=httpx.Response(204)
    )
    client.team.revoke_invitation(7)  # Should not raise


def test_team_requires_agency(client, mock_transport):
    from certwarden.exceptions import PermissionError
    mock_transport.post("/api/v1/team/invite").mock(
        return_value=httpx.Response(403, json={"detail": "Agency tier required"})
    )
    with pytest.raises(PermissionError):
        client.team.invite("x@x.com")
