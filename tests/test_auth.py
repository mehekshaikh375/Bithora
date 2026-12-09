import pytest

from app.models import User

GOOD = {"username": "bob", "email": "bob@example.com", "password": "Passw0rd123"}


def test_register_creates_user_hashed_password_and_funded_portfolio(client):
    r = client.post("/api/auth/register", json=GOOD)
    assert r.status_code == 201 and r.get_json()["user"]["username"] == "bob"
    user = User.query.filter_by(username="bob").one()
    assert user.password_hash != GOOD["password"] and user.password_hash.startswith(("scrypt", "pbkdf2"))
    assert client.get("/api/portfolio").get_json()["cash_balance"] == "100000.00"


@pytest.mark.parametrize("patch", [{"username": "a"}, {"email": "nope"}, {"password": "short1"},
                                   {"password": "onlyletters"}, {"password": "12345678"}])
def test_register_validation(client, patch):
    r = client.post("/api/auth/register", json={**GOOD, **patch})
    assert r.status_code == 400 and r.get_json()["details"]


def test_register_rejects_non_json_body(client):
    assert client.post("/api/auth/register", data="x").status_code == 400


def test_duplicate_username_and_email(auth_client):
    r = auth_client.post("/api/auth/register",
                         json={"username": "ALICE", "email": "other@example.com", "password": "Passw0rd123"})
    assert r.status_code == 409
    r = auth_client.post("/api/auth/register",
                         json={"username": "alice2", "email": "alice@example.com", "password": "Passw0rd123"})
    assert r.status_code == 409


def test_login_logout_me(client):
    client.post("/api/auth/register", json=GOOD)
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/auth/login", json={"identifier": "bob", "password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"identifier": "bob@example.com", "password": GOOD["password"]}).status_code == 200
    assert client.get("/api/auth/me").get_json()["user"]["email"] == "bob@example.com"
    client.post("/api/auth/logout")
    assert client.get("/api/auth/me").status_code == 401


def test_private_routes_are_protected(client):
    for url in ("/api/portfolio", "/api/watchlist", "/api/transactions", "/api/transactions/summary"):
        assert client.get(url).status_code == 401
    assert client.post("/api/trade/buy", json={"coin_id": "bitcoin", "quantity": "1"}).status_code == 401
    r = client.get("/portfolio")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_all_private_pages_render_when_logged_in(auth_client):
    for page in ("/watchlist", "/portfolio", "/trade", "/transactions"):
        r = auth_client.get(page)
        assert r.status_code == 200 and b"alice" in r.data
    assert auth_client.get("/login").status_code == 302  # already logged in -> redirected home
