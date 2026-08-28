from app.models.user import User


def test_register_creates_user_and_returns_token(client):
    resp = client.post(
        "/api/auth/register",
        json={"email": "new@example.com", "password": "Password123"},
    )
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["accessToken"]
    assert body["user"]["email"] == "new@example.com"
    assert "passwordHash" not in body["user"]
    assert "password_hash" not in body["user"]


def test_register_rejects_duplicate_email(client):
    client.post(
        "/api/auth/register", json={"email": "dup@example.com", "password": "Password123"}
    )
    resp = client.post(
        "/api/auth/register", json={"email": "dup@example.com", "password": "Password123"}
    )
    assert resp.status_code == 409


def test_register_rejects_weak_password(client):
    resp = client.post(
        "/api/auth/register", json={"email": "weak@example.com", "password": "short"}
    )
    assert resp.status_code == 422


def test_password_is_hashed_not_stored_plaintext(client, db):
    client.post(
        "/api/auth/register", json={"email": "hash@example.com", "password": "Password123"}
    )
    user = User.query.filter_by(email="hash@example.com").first()
    assert user.password_hash != "Password123"
    assert user.check_password("Password123")


def test_login_succeeds_with_correct_credentials(client):
    client.post(
        "/api/auth/register", json={"email": "login@example.com", "password": "Password123"}
    )
    resp = client.post(
        "/api/auth/login", json={"email": "login@example.com", "password": "Password123"}
    )
    assert resp.status_code == 200
    assert resp.get_json()["accessToken"]


def test_login_fails_with_wrong_password(client):
    client.post(
        "/api/auth/register", json={"email": "login2@example.com", "password": "Password123"}
    )
    resp = client.post(
        "/api/auth/login", json={"email": "login2@example.com", "password": "WrongPass1"}
    )
    assert resp.status_code == 401


def test_me_requires_authentication(client):
    resp = client.get("/api/auth/me")
    assert resp.status_code == 401


def test_me_returns_current_user_with_valid_token(client):
    register_resp = client.post(
        "/api/auth/register", json={"email": "me@example.com", "password": "Password123"}
    )
    token = register_resp.get_json()["accessToken"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.get_json()["email"] == "me@example.com"


def test_matches_endpoint_requires_authentication(client):
    resp = client.get("/api/matches")
    assert resp.status_code == 401
