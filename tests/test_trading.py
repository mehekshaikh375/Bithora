from decimal import Decimal

import pytest

from app.models import Transaction


def buy(c, qty, coin="bitcoin"):
    return c.post("/api/trade/buy", json={"coin_id": coin, "quantity": qty})


def sell(c, qty, coin="bitcoin"):
    return c.post("/api/trade/sell", json={"coin_id": coin, "quantity": qty})


def cash(c):
    return Decimal(c.get("/api/portfolio").get_json()["cash_balance"])


def test_buy_updates_cash_and_holding(auth_client, set_price):
    set_price(100)
    r = buy(auth_client, "2.5")
    assert r.status_code == 201
    assert Decimal(r.get_json()["transaction"]["total"]) == Decimal("250.00")
    p = auth_client.get("/api/portfolio").get_json()
    assert Decimal(p["cash_balance"]) == Decimal("99750.00")
    assert Decimal(p["holdings"][0]["quantity"]) == Decimal("2.5")


def test_decimal_precision_no_float_errors(auth_client, set_price):
    set_price("0.1")
    buy(auth_client, "0.1")
    buy(auth_client, "0.2")
    h = auth_client.get("/api/portfolio").get_json()["holdings"][0]
    assert Decimal(h["quantity"]) == Decimal("0.3")  # float 0.1+0.2 would be 0.30000000000000004


def test_average_purchase_price(auth_client, set_price):
    set_price(100); buy(auth_client, "1")
    set_price(200); buy(auth_client, "1")
    assert Decimal(auth_client.get("/api/portfolio").get_json()["holdings"][0]["avg_buy_price"]) == Decimal("150")


def test_buy_more_than_cash_is_rejected_and_logged(auth_client, set_price):
    set_price(100000)
    r = buy(auth_client, "2")
    assert r.status_code == 422 and "Insufficient virtual cash" in r.get_json()["message"]
    assert cash(auth_client) == Decimal("100000.00")
    t = Transaction.query.one()
    assert t.status == "failed" and "Insufficient" in t.failure_reason


def test_cannot_sell_more_than_owned_or_without_holding(auth_client, set_price):
    set_price(100)
    assert sell(auth_client, "1").status_code == 422
    buy(auth_client, "1")
    r = sell(auth_client, "1.00000001")
    assert r.status_code == 422 and "you own" in r.get_json()["message"]
    assert cash(auth_client) == Decimal("99900.00")
    assert Transaction.query.filter_by(status="failed").count() == 2


def test_sell_realizes_profit_and_removes_empty_holding(auth_client, set_price):
    set_price(100); buy(auth_client, "1")
    set_price(150)
    assert sell(auth_client, "1").status_code == 201
    p = auth_client.get("/api/portfolio").get_json()
    assert Decimal(p["cash_balance"]) == Decimal("100050.00") and p["holdings"] == []
    assert Decimal(p["realized_pnl"]) == Decimal("50.00")


def test_partial_sell_keeps_average_price(auth_client, set_price):
    set_price(100); buy(auth_client, "4")
    set_price(110); sell(auth_client, "1")
    h = auth_client.get("/api/portfolio").get_json()["holdings"][0]
    assert Decimal(h["quantity"]) == Decimal("3") and Decimal(h["avg_buy_price"]) == Decimal("100")


@pytest.mark.parametrize("qty", ["abc", "-1", "0", "0.000000001", "1e100", None, "", True, "NaN"])
def test_invalid_quantities_rejected(auth_client, set_price, qty):
    set_price(100)
    assert buy(auth_client, qty).status_code == 400
    assert cash(auth_client) == Decimal("100000.00")


def test_unknown_coin_and_bad_json(auth_client):
    assert buy(auth_client, "1", coin="nope").status_code == 404
    assert auth_client.post("/api/trade/buy", data="x").status_code == 400


def test_users_cannot_see_each_others_transactions(client, set_price):
    set_price(100)
    client.post("/api/auth/register", json={"username": "user_one", "email": "u1@x.com", "password": "Passw0rd123"})
    buy(client, "1")
    client.post("/api/auth/logout")
    client.post("/api/auth/register", json={"username": "user_two", "email": "u2@x.com", "password": "Passw0rd123"})
    assert client.get("/api/transactions").get_json()["transactions"] == []


def test_history_filters_and_monitoring_summary(auth_client, set_price):
    set_price(100)
    buy(auth_client, "1"); buy(auth_client, "1"); sell(auth_client, "1"); sell(auth_client, "50")  # last fails
    tx = auth_client.get("/api/transactions").get_json()["transactions"]
    assert len(tx) == 4 and tx[0]["status"] == "failed" and tx[0]["simulated"] is True
    assert len(auth_client.get("/api/transactions?type=buy").get_json()["transactions"]) == 2
    assert len(auth_client.get("/api/transactions?status=failed").get_json()["transactions"]) == 1
    assert len(auth_client.get("/api/transactions?coin_id=bitcoin&type=sell&status=success").get_json()["transactions"]) == 1
    assert auth_client.get("/api/transactions?coin_id=ethereum").get_json()["transactions"] == []
    assert auth_client.get("/api/transactions?type=hold").status_code == 400
    s = auth_client.get("/api/transactions/summary").get_json()
    assert (s["successful"], s["failed"], s["simulated"], s["buys"], s["sells"]) == (3, 1, 4, 2, 1)
    assert Decimal(s["volume"]) == Decimal("300.00") and Decimal(s["success_rate"]) == Decimal("75.00")
