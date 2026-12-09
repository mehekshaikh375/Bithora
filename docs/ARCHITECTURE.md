# Architecture

```
Browser (Bootstrap, Chart.js, vanilla JS)
   | fetch() JSON               | HTML pages (Jinja templates)
   v                            v
Flask app (application factory)
   routes/    pages, auth, market, watchlist, portfolio, trading, health   (HTTP only)
   services/  auth, market, watchlist, portfolio, trading, coingecko_client (business rules)
   models/    SQLAlchemy ORM  ->  MySQL (PyMySQL driver, Flask-Migrate migrations)
   utils/     validators, errors, decimal_utils, TTL cache
   services/coingecko_client -> CoinGecko REST API
```

## Market data fallback chain
1. Fresh cache (`CACHE_TTL_SECONDS`).
2. Live CoinGecko (8 s timeout). On any failure a 30 s cooldown avoids hammering it.
3. Last good cached copy (`source: stale`).
4. Bundled `backend/app/data/sample_market.json` (`source: sample`). Chart history is then a deterministic illustrative series, labelled as sample data.

## Trade flow (`trading_service.execute_trade`)
validate coin and price -> parse quantity (Decimal) -> lock portfolio/holding rows -> check cash or holdings -> update cash, holding and average price -> insert transaction -> commit. Any rule violation rolls back, stores a `failed` transaction with the reason, and returns HTTP 422.

## Pages and JS
| Page | Template | Script |
|---|---|---|
| Market overview (`/`) | dashboard.html | dashboard.js |
| Coin detail (`/coin/<id>`) | coin_detail.html | coin_detail.js |
| Watchlist | watchlist.html | watchlist.js |
| Portfolio | portfolio.html | portfolio.js |
| Trade | trade.html | trading.js |
| Transactions | transactions.html | transactions.js |
| Login / Register | auth/*.html | inline |

`static/js/api.js` (fetch wrapper, formatters, alerts) loads on every page.
