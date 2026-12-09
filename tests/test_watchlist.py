def test_add_list_remove(auth_client):
    assert auth_client.post("/api/watchlist", json={"coin_id": "bitcoin"}).status_code == 201
    assert auth_client.post("/api/watchlist", json={"coin_id": "bitcoin"}).status_code == 409
    coins = auth_client.get("/api/watchlist").get_json()["coins"]
    assert [c["id"] for c in coins] == ["bitcoin"] and coins[0]["price"] > 0
    assert auth_client.delete("/api/watchlist/bitcoin").status_code == 200
    assert auth_client.get("/api/watchlist").get_json()["coins"] == []
    assert auth_client.delete("/api/watchlist/bitcoin").status_code == 404


def test_unknown_or_invalid_coin(auth_client):
    assert auth_client.post("/api/watchlist", json={"coin_id": "nope"}).status_code == 404
    assert auth_client.post("/api/watchlist", json={}).status_code == 400


def test_watchlists_are_per_user(client):
    client.post("/api/auth/register", json={"username": "user_one", "email": "u1@x.com", "password": "Passw0rd123"})
    client.post("/api/watchlist", json={"coin_id": "solana"})
    client.post("/api/auth/logout")
    client.post("/api/auth/register", json={"username": "user_two", "email": "u2@x.com", "password": "Passw0rd123"})
    assert client.get("/api/watchlist").get_json()["coins"] == []
