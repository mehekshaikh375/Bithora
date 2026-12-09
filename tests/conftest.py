import pytest

from app import create_app
from app.extensions import db
from app.services import coingecko_client
from app.services.coingecko_client import CoinGeckoError
from app.utils.cache import cache


@pytest.fixture(autouse=True)
def offline_coingecko(monkeypatch):
    """Tests never touch the network: CoinGecko is 'down' unless a test sets a price."""
    def down(*args, **kwargs):
        raise CoinGeckoError("offline in tests")

    monkeypatch.setattr(coingecko_client, "fetch_markets", down)
    monkeypatch.setattr(coingecko_client, "fetch_history", down)
    cache.clear()
    yield
    cache.clear()


@pytest.fixture()
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def set_price(monkeypatch):
    """set_price(100) makes CoinGecko 'live' with bitcoin at that price."""
    def _set(price):
        raw = [{"id": "bitcoin", "symbol": "btc", "name": "Bitcoin", "current_price": price,
                "market_cap": 1, "total_volume": 1, "market_cap_rank": 1,
                "price_change_percentage_24h": 1.5}]
        monkeypatch.setattr(coingecko_client, "fetch_markets", lambda limit: raw)
        cache.clear()
    return _set


@pytest.fixture()
def auth_client(client):
    resp = client.post("/api/auth/register",
                       json={"username": "alice", "email": "alice@example.com", "password": "Passw0rd123"})
    assert resp.status_code == 201
    return client
