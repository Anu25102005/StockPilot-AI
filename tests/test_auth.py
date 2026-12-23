
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from backend.app.auth import get_current_user, require_admin


def make_credentials():
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="test-token"
    )


def test_valid_staff_token(monkeypatch):

    mock_user = SimpleNamespace(
        id="staff-123",
        email="staff@example.com"
    )

    monkeypatch.setattr(
        "backend.app.auth.supabase.auth.get_user",
        lambda token: SimpleNamespace(user=mock_user)
    )

    mock_response = MagicMock()
    mock_response.data = [{"role": "staff"}]

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.auth.supabase.table",
        lambda name: mock_table
    )

    result = get_current_user(make_credentials())

    assert result["id"] == "staff-123"
    assert result["role"] == "staff"


def test_invalid_token_returns_401(monkeypatch):

    def reject_token(token):
        raise Exception("Invalid token")

    monkeypatch.setattr(
        "backend.app.auth.supabase.auth.get_user",
        reject_token
    )

    with pytest.raises(HTTPException) as error:
        get_current_user(make_credentials())

    assert error.value.status_code == 401


def test_missing_credentials_returns_401():

    with pytest.raises(HTTPException) as error:
        get_current_user(None)

    assert error.value.status_code == 401


def test_missing_user_role_returns_403(monkeypatch):

    mock_user = SimpleNamespace(
        id="user-123",
        email="user@example.com"
    )

    monkeypatch.setattr(
        "backend.app.auth.supabase.auth.get_user",
        lambda token: SimpleNamespace(user=mock_user)
    )

    mock_response = MagicMock()
    mock_response.data = []

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value = (
        mock_response
    )

    monkeypatch.setattr(
        "backend.app.auth.supabase.table",
        lambda name: mock_table
    )

    with pytest.raises(HTTPException) as error:
        get_current_user(make_credentials())

    assert error.value.status_code == 403


def test_require_admin_rejects_staff():

    staff_user = {
        "id": "staff-123",
        "email": "staff@example.com",
        "role": "staff"
    }

    with pytest.raises(HTTPException) as error:
        require_admin(staff_user)

    assert error.value.status_code == 403


def test_require_admin_accepts_admin():

    admin_user = {
        "id": "admin-123",
        "email": "admin@example.com",
        "role": "admin"
    }

    result = require_admin(admin_user)

    assert result["role"] == "admin"
