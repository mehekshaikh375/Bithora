import pytest
import requests

from app.services import coingecko_client
from app.services.coingecko_client import CoinGeckoError
from app.utils.cache import cache


def test_falls_back_to_sample_data_when_coingecko_is_down(client):
    d = client.get("/api/market/coins").get_json()
    assert d["source"] == "sample" and len(d["coins"]) == 20 == d["total_tracked"]


def test_search_and_sort(client):
    assert [c["id"] for c in client.get("/api/market/coins?search=sol").get_json()["coins"]] == ["solana"]
    prices = [c["price"] for c in client.get("/api/market/coins?sort=price&order=desc").get_json()["coins"]]
    assert prices == sorted(prices, reverse=True)
    assert client.get("/api/market/coins?sort=bogus").status_code == 400
    assert client.get("/api/market/coins?order=sideways").status_code == 400


def test_overview_gainers_and_losers(client):
    d = client.get("/api/market/overview").get_json()
    gainers, losers = d["top_gainers"], d["top_losers"]
    assert len(gainers) == len(losers) == 3
    assert gainers[0]["change_24h"] >= gainers[-1]["change_24h"]
    assert losers[0]["change_24h"] <= losers[-1]["change_24h"]
    assert d["total_tracked"] == 20 and d["market_cap_total"] > 0


def test_coin_detail_and_404(client):
    c = client.get("/api/market/coins/bitcoin").get_json()["coin"]
    assert c["symbol"] == "BTC" and c["high_24h"] > c["low_24h"]
    assert client.get("/api/market/coins/not-a-coin").status_code == 404
    assert client.get("/api/market/coins/BAD%20ID!").status_code == 400


def test_history_sample_and_validation(client):
    d = client.get("/api/market/coins/bitcoin/history?days=7").get_json()
    assert d["source"] == "sample" and len(d["prices"]) > 10
    assert client.get("/api/market/coins/bitcoin/history?days=3").status_code == 400
    assert client.get("/api/market/coins/bitcoin/history?days=abc").status_code == 400


def test_live_data_is_used_and_cached_copy_served_when_api_fails(client, set_price, monkeypatch):
    set_price(123.45)
    d = client.get("/api/market/coins").get_json()
    assert d["source"] == "live" and d["coins"][0]["price"] == 123.45
    cache.delete("markets")  # expire the fresh copy
    monkeypatch.setattr(coingecko_client, "fetch_markets",
                        lambda limit: (_ for _ in ()).throw(CoinGeckoError("down")))
    d = client.get("/api/market/coins").get_json()
    assert d["source"] == "stale" and d["coins"][0]["price"] == 123.45


def test_malformed_live_payload_does_not_crash(client, monkeypatch):
    monkeypatch.setattr(coingecko_client, "fetch_markets", lambda limit: [{"no_id": True}])
    d = client.get("/api/market/coins").get_json()
    assert d["source"] == "sample"


@pytest.mark.parametrize("status", [429, 500])
def test_client_translates_http_errors(app, monkeypatch, status):
    class Resp:
        status_code, ok = status, False
    monkeypatch.setattr(requests, "get", lambda *a, **k: Resp())
    with pytest.raises(CoinGeckoError):
        coingecko_client._get("/x", {})


def test_client_translates_network_errors(app, monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError("no network")
    monkeypatch.setattr(requests, "get", boom)
    with pytest.raises(CoinGeckoError):
        coingecko_client._get("/x", {})
