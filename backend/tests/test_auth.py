"""Authentication and protected route tests."""
from __future__ import annotations

from tests.conftest import register_and_get_headers


def test_register_and_login_success(client):
    reg_res = client.post(
        "/api/auth/register",
        json={
            "name": "Likhitha",
            "email": "likhitha@example.com",
            "password": "Password123!",
        },
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["access_token"]
    assert reg_data["user"]["email"] == "likhitha@example.com"
    assert "password_hash" not in reg_data["user"]

    login_res = client.post(
        "/api/auth/login",
        json={"email": "LIKHITHA@example.com", "password": "Password123!"},
    )
    assert login_res.status_code == 200
    assert login_res.json()["user"]["name"] == "Likhitha"


def test_duplicate_email_rejected(client):
    register_and_get_headers(client, email="dup@example.com")
    res = client.post(
        "/api/auth/register",
        json={
            "name": "Second User",
            "email": "dup@example.com",
            "password": "Password123!",
        },
    )
    assert res.status_code == 409


def test_invalid_login_rejected(client):
    register_and_get_headers(client, email="user@example.com", password="Password123!")

    wrong_pw = client.post(
        "/api/auth/login",
        json={"email": "user@example.com", "password": "WrongPassword!"},
    )
    assert wrong_pw.status_code == 401

    unknown_email = client.post(
        "/api/auth/login",
        json={"email": "missing@example.com", "password": "Password123!"},
    )
    assert unknown_email.status_code == 401


def test_protected_routes_require_valid_token_and_logout_revokes(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/trips").status_code == 401
    assert client.get("/api/bookings").status_code == 401

    bad_headers = {"Authorization": "Bearer invalid.jwt.token"}
    assert client.get("/api/auth/me", headers=bad_headers).status_code == 401

    headers = register_and_get_headers(client, email="session@example.com")
    me_res = client.get("/api/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "session@example.com"

    logout_res = client.post("/api/auth/logout", headers=headers)
    assert logout_res.status_code == 200

    after_logout = client.get("/api/auth/me", headers=headers)
    assert after_logout.status_code == 401


def test_invalid_registration_inputs(client):
    short_pw = client.post(
        "/api/auth/register",
        json={"name": "User", "email": "short@example.com", "password": "123"},
    )
    assert short_pw.status_code == 422

    bad_email = client.post(
        "/api/auth/register",
        json={"name": "User", "email": "not-an-email", "password": "Password123!"},
    )
    assert bad_email.status_code == 422
