from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.database import supabase, supabase_auth

client = TestClient(app)


def fake_user():
    return SimpleNamespace(
        id="test-user-123",
        email="test@example.com"
    )


def test_register_with_email_confirmation(monkeypatch):
    response_data = SimpleNamespace(
        user=fake_user(),
        session=None
    )

    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_up",
        lambda credentials: response_data
    )

    mock_upsert = MagicMock()
    monkeypatch.setattr(supabase, "table", lambda name: mock_upsert)

    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert response.json()["email_confirmation_required"] is True
    mock_upsert.upsert.assert_called_once()


def test_register_with_active_session(monkeypatch):
    session = SimpleNamespace(access_token="test-token")
    response_data = SimpleNamespace(user=fake_user(), session=session)

    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_up",
        lambda credentials: response_data
    )

    mock_upsert = MagicMock()
    monkeypatch.setattr(supabase, "table", lambda name: mock_upsert)

    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "test-token"
    assert response.json()["user"]["role"] == "staff"


def test_register_user_missing(monkeypatch):
    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_up",
        lambda credentials: SimpleNamespace(user=None, session=None)
    )

    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 400


def test_login_success(monkeypatch):
    session = SimpleNamespace(access_token="login-token")
    response_data = SimpleNamespace(user=fake_user(), session=session)

    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_in_with_password",
        lambda credentials: response_data
    )

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value.data = [
        {"role": "staff"}
    ]

    monkeypatch.setattr(supabase, "table", lambda name: mock_table)

    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "login-token"
    assert response.json()["user"]["role"] == "staff"


def test_login_missing_user_role(monkeypatch):
    session = SimpleNamespace(access_token="login-token")
    response_data = SimpleNamespace(user=fake_user(), session=session)

    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_in_with_password",
        lambda credentials: response_data
    )

    mock_table = MagicMock()
    mock_table.select.return_value.eq.return_value.execute.return_value.data = []

    monkeypatch.setattr(supabase, "table", lambda name: mock_table)

    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 403


def test_login_invalid_credentials(monkeypatch):
    def raise_error(credentials):
        raise Exception("Invalid credentials")

    monkeypatch.setattr(
        supabase_auth.auth,
        "sign_in_with_password",
        raise_error
    )

    response = client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "password123"}
    )

    assert response.status_code == 401


def test_profile_requires_authentication():
    response = client.get("/auth/me")
    assert response.status_code == 401
