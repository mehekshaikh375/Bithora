# Bithora REST API

Base URL: `http://127.0.0.1:5000`. JSON in, JSON out. Authentication is session-cookie based: call register/login first and send the cookie back (browsers and Postman do this automatically).

Errors look like `{"error": "...", "message": "..."}` (validation errors add `"details"`). Status codes: 400 invalid input, 401 not logged in, 404 not found, 409 duplicate, 422 rejected trade, 503 database or price unavailable.

Money and quantities are returned as **strings** (exact Decimal values). Market data (prices, % changes) are JSON numbers.

## Auth

### Register
`POST /api/auth/register` — success: **201**

Request body:
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "Passw0rd123"
}
```

Response example:
```json
{
  "user": {
    "id": 1,
    "username": "alice",
    "email": "alice@example.com"
  }
}
```

### Login
`POST /api/auth/login` — success: **200**

Request body:
```json
{
  "identifier": "demo",
  "password": "Demo@12345"
}
```

Response example:
```json
{
  "user": {
    "id": 1,
    "username": "demo",
    "email": "demo@example.com"
  }
}
```

### Current user
`GET /api/auth/me` — success: **200** (login required)

Response example:
```json
{
  "user": {
    "id": 1,
    "username": "demo",
    "email": "demo@example.com"
  }
}
```

### Logout
`POST /api/auth/logout` — success: **200**

Response example:
```json
{
  "message": "Logged out"
}
```

## Market

### Market overview
`GET /api/market/overview` — success: **200**

Response example:
```json
{
  "total_tracked": 20,
  "source": "live",
  "market_cap_total": 2900000000000.0,
  "volume_total": 190000000000.0,
  "top_gainers": [
    "...3 coins"
  ],
  "top_losers": [
    "...3 coins"
  ],
  "updated_at": "2026-12-08T10:00:00+00:00"
}
```

### List coins (search/sort)
`GET /api/market/coins?search=sol&sort=price&order=desc` — success: **200**

Response example:
```json
{
  "coins": [
    {
      "id": "solana",
      "symbol": "SOL",
      "name": "Solana",
      "rank": 6,
      "price": 138,
      "change_24h": 3.72,
      "market_cap": 76000000000.0,
      "volume": 3800000000.0
    }
  ],
  "source": "live",
  "total_tracked": 20
}
```

### Coin details
`GET /api/market/coins/bitcoin` — success: **200**

Response example:
```json
{
  "coin": {
    "id": "bitcoin",
    "symbol": "BTC",
    "price": 91500,
    "high_24h": 94000,
    "low_24h": 90000,
    "change_1h": 0.2,
    "change_24h": 1.84,
    "change_7d": 3.2,
    "change_30d": 8.4
  }
}
```

### Price history (days: 1,7,30,90,365)
`GET /api/market/coins/bitcoin/history?days=7` — success: **200**

Response example:
```json
{
  "coin_id": "bitcoin",
  "days": 7,
  "source": "live",
  "prices": [
    [
      1794148091666,
      90020.2
    ],
    "..."
  ]
}
```

## Watchlist

### Add coin
`POST /api/watchlist` — success: **201** (login required)

Request body:
```json
{
  "coin_id": "bitcoin"
}
```

Response example:
```json
{
  "message": "Bitcoin added to watchlist",
  "coin": {
    "id": "bitcoin"
  }
}
```

### List watchlist
`GET /api/watchlist` — success: **200** (login required)

Response example:
```json
{
  "coins": [
    {
      "id": "bitcoin",
      "symbol": "BTC",
      "price": 91500,
      "change_24h": 1.84
    }
  ]
}
```

### Remove coin
`DELETE /api/watchlist/bitcoin` — success: **200** (login required)

Response example:
```json
{
  "message": "Removed from watchlist"
}
```

## Portfolio

### Portfolio summary
`GET /api/portfolio` — success: **200** (login required)

Response example:
```json
{
  "cash_balance": "95275.00",
  "total_invested": "4725.00",
  "holdings_value": "4725.00",
  "total_value": "100000.00",
  "unrealized_pnl": "0.00",
  "realized_pnl": "0.00",
  "total_pnl": "0.00",
  "total_pnl_pct": "0.00",
  "holdings": [
    {
      "coin_id": "ethereum",
      "quantity": "1.5000000000",
      "avg_buy_price": "3150.0000000000",
      "value": "4725.00",
      "pnl": "0.00"
    }
  ],
  "allocation": [
    {
      "label": "ETH",
      "value": "4725.00"
    },
    {
      "label": "Cash",
      "value": "95275.00"
    }
  ],
  "price_source": "live"
}
```

## Trading

### Buy (simulated)
`POST /api/trade/buy` — success: **201** (login required)

Request body:
```json
{
  "coin_id": "ethereum",
  "quantity": "1.5"
}
```

Response example:
```json
{
  "message": "Bought 1.5 ETH (simulated)",
  "transaction": {
    "id": 1,
    "type": "buy",
    "status": "success",
    "quantity": "1.5000000000",
    "price": "3150.0000000000",
    "total": "4725.00",
    "simulated": true
  },
  "cash_balance": "95275.00",
  "price_source": "live"
}
```

### Sell (simulated)
`POST /api/trade/sell` — success: **201** (login required)

Request body:
```json
{
  "coin_id": "ethereum",
  "quantity": "0.5"
}
```

Response example:
```json
{
  "message": "Sold 0.5 ETH (simulated)",
  "transaction": {
    "type": "sell",
    "realized_pnl": "0.00"
  },
  "cash_balance": "96850.00"
}
```

## Transactions

### Transaction history (filters: coin_id, type, status)
`GET /api/transactions?coin_id=ethereum&type=buy&status=success` — success: **200** (login required)

Response example:
```json
{
  "transactions": [
    {
      "id": 1,
      "coin_id": "ethereum",
      "type": "buy",
      "status": "success",
      "failure_reason": null,
      "total": "4725.00",
      "created_at": "2026-12-08T10:00:00Z"
    }
  ]
}
```

### Monitoring summary
`GET /api/transactions/summary` — success: **200** (login required)

Response example:
```json
{
  "successful": 2,
  "failed": 2,
  "simulated": 4,
  "buys": 1,
  "sells": 1,
  "volume": "6300.00",
  "success_rate": "50.00"
}
```

## System

### Health check
`GET /api/health` — success: **200**

Response example:
```json
{
  "status": "ok",
  "database": "connected"
}
```

## Trade errors (422)
```json
{"error": "Error", "message": "Insufficient virtual cash: order costs $9,150,000.00, available $95,275.00"}
```
Rejected trades are stored in `transactions` with `status: failed` and a `failure_reason`.

