from sqlalchemy.exc import OperationalError

from app.extensions import db


def test_health_reports_ok(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.get_json() == {"status": "ok", "database": "connected"}


def test_health_returns_503_when_database_is_down(client, monkeypatch):
    def broken(*a, **k):
        raise OperationalError("SELECT 1", {}, Exception("down"))
    monkeypatch.setattr(db.session, "execute", broken)
    r = client.get("/api/health")
    assert r.status_code == 503 and r.get_json()["database"] == "unavailable"


def test_unknown_api_route_returns_json_404(client):
    r = client.get("/api/does-not-exist")
    assert r.status_code == 404 and r.get_json()["error"] == "Not Found"


def test_pages_and_static_files_are_served_from_frontend(client):
    assert b"CryptoX" in client.get("/").data
    css = client.get("/static/css/style.css")
    assert css.status_code == 200 and b"--cx-bg" in css.data
    css.close()
    for page in ("/login", "/register", "/coin/bitcoin"):
        assert client.get(page).status_code == 200


def test_database_failure_returns_clean_503_json(client, monkeypatch):
    from app.services import auth_service

    def broken(*a, **k):
        raise OperationalError("SELECT", {}, Exception("db gone"))
    monkeypatch.setattr(auth_service, "authenticate", broken)
    assert client.get("/api/market/coins").status_code == 200  # market data does not need the DB
    r = client.post("/api/auth/login", json={"identifier": "alice", "password": "Passw0rd123"})
    assert r.status_code == 503 and "database" in r.get_json()["message"].lower()
