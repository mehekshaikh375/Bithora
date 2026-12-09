from decimal import Decimal


def test_new_portfolio_is_all_cash(auth_client):
    p = auth_client.get("/api/portfolio").get_json()
    assert Decimal(p["total_value"]) == Decimal("100000.00") and Decimal(p["total_pnl"]) == 0
    assert p["holdings"] == [] and p["allocation"] == [{"label": "Cash", "value": "100000.00"}]


def test_unrealized_pnl_follows_market_price(auth_client, set_price):
    set_price(100)
    auth_client.post("/api/trade/buy", json={"coin_id": "bitcoin", "quantity": "2"})
    set_price(120)
    p = auth_client.get("/api/portfolio").get_json()
    h = p["holdings"][0]
    assert Decimal(p["total_invested"]) == 200 and Decimal(p["holdings_value"]) == 240
    assert Decimal(h["pnl"]) == 40 and Decimal(h["pnl_pct"]) == Decimal("20.00")
    assert Decimal(p["total_value"]) == Decimal("99800.00") + 240
    assert Decimal(p["total_pnl"]) == 40
    assert {a["label"] for a in p["allocation"]} == {"BTC", "Cash"}
