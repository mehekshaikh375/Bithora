# Database

Six tables (InnoDB, utf8mb4). Exact DDL: `database/schema.sql`; versioned migration: `database/migrations/versions/`.

| Table | Purpose | Key columns |
|---|---|---|
| `users` | Accounts | `username` (unique), `email` (unique), `password_hash` |
| `cryptocurrencies` | Local reference row per coin | `coingecko_id` (unique), `symbol`, `name` |
| `watchlists` | User favourites | FK `user_id`, FK `crypto_id`, unique (`user_id`,`crypto_id`) |
| `portfolios` | One per user | FK `user_id` (unique), `cash_balance` NUMERIC(20,2) |
| `portfolio_holdings` | Coins owned | FK `portfolio_id`, FK `crypto_id`, `quantity` and `avg_buy_price` NUMERIC(28,10), unique pair |
| `transactions` | Every order attempt | FK `user_id`, FK `crypto_id`, `type` buy/sell, `quantity`, `price`, `total`, `realized_pnl`, `status` success/failed, `failure_reason`, `simulated`, `created_at` |

```
users 1--1 portfolios 1--* portfolio_holdings *--1 cryptocurrencies
users 1--* watchlists *--1 cryptocurrencies
users 1--* transactions *--1 cryptocurrencies
```
Deleting a user cascades to their portfolio, watchlist and transactions. Prices and market caps are **not** stored: they come from CoinGecko at request time.

## Commands
```powershell
cd backend
flask --app run db upgrade                    # apply migrations
flask --app run db migrate -m "describe change"   # after editing models
flask --app run db upgrade
```
