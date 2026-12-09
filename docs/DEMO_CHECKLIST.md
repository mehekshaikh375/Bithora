# Demo and verification checklist

## Verified in the build environment
- [x] `pytest`: 50 tests pass (auth, market incl. fallbacks, watchlist, portfolio maths, trading rules, health, DB-error handling).
- [x] Migration applied to a real MariaDB 10.11 server (a MySQL-compatible server); `seed.py` ran; DB password containing `#` and `@` works.
- [x] Running Flask server over HTTP: pages return 200, protected pages redirect to `/login`, login, watchlist, buy, rejected oversell and overspend (logged as failed), partial sell, monitoring summary and portfolio totals all correct; rows confirmed in the database.
- [x] CoinGecko unreachable from the build environment: sample-data fallback worked.

## Please verify on your laptop (not testable in the build environment)
- [ ] MySQL 8 (Oracle) connection and `flask --app run db upgrade` succeed.
- [ ] Browser rendering: layout, mobile sidebar, Chart.js price chart and pie chart (needs CDN access).
- [ ] Live CoinGecko data shows the green "Live data" badge.
- [ ] `pytest -v` passes on Windows.

## Demo script (5 minutes)
1. Market page: search "sol", sort by 24h, point out the data-source badge and gainers/losers.
2. Open Bitcoin: switch 24H -> 1Y.
3. Register, star two coins, open Watchlist.
4. Trade: buy 0.5 BTC; try to buy more than your cash (rejected); try to sell more than you own (rejected).
5. Portfolio: P/L cards and allocation pie. Transactions: filter failed orders; explain the monitoring cards.
6. Show `/api/health`, run `pytest`, and import the Postman collection.

## Screenshots
Save screenshots of each page into `docs/screenshots/` for your GitHub README.
