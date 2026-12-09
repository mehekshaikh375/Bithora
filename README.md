
# Bithora: cryptocurrency market and simulated-portfolio dashboard

An original portfolio project (not affiliated with any exchange): a dark, responsive crypto dashboard built with **Flask, SQLAlchemy, MySQL, Bootstrap 5 and Chart.js**, using the **CoinGecko API** for market data.

**Everything is simulated.** No real money, wallets, deposits or withdrawals. Every user gets $100,000 of virtual cash.

## Features
- **Market overview** for the top 20 coins: price, 1h/24h/7d change, market cap, volume, top gainers/losers, search and sorting.
- **Coin details** with 24h high/low, period changes and a Chart.js price history (24H / 7D / 30D / 90D / 1Y).
- **Watchlist** saved per user in MySQL.
- **Simulated trading** with balance validation, no overselling, Decimal arithmetic and average-buy-price tracking.
- **Portfolio**: value, cash, invested amount, unrealized/realized profit & loss, holdings table, allocation pie chart.
- **Transactions + monitoring**: successful, failed and simulated order counts, success rate, filters by coin / type / status. Rejected orders are recorded with the reason.
- **Authentication**: registration, login/logout, hashed passwords, session cookies, protected routes.
- **Resilient market data**: live CoinGecko, then cached copy, then bundled sample data, so an API failure never crashes the app.

## Project structure
```
CryptoX/
  backend/   app/{models,routes,services,utils,data}, config.py, run.py, seed.py, requirements.txt
  frontend/  templates/ (Jinja pages), static/{css,js,images}
  database/  schema.sql, migrations/ (Flask-Migrate / Alembic)
  tests/     pytest suite (SQLite in memory, no network)
  postman/   CryptoX.postman_collection.json
  docs/      ARCHITECTURE.md, DATABASE.md, API.md, DEMO_CHECKLIST.md, screenshots/
```
Layering: `routes` (HTTP only) -> `services` (business logic) -> `models` (SQLAlchemy). `utils` holds validation, errors, Decimal helpers and the cache.

---
## Setup on Windows (PowerShell + VS Code)

### 1. Extract and open
Right-click `CryptoX.zip` -> **Extract All** (e.g. into `C:\Users\<you>\Documents`), then in VS Code: **File -> Open Folder -> CryptoX**. Open a terminal with **Ctrl+`** (PowerShell).

### 2. Python environment
Requires Python 3.10+ (`python --version`).
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```
If activation is blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then retry.
In VS Code press **Ctrl+Shift+P -> Python: Select Interpreter** and choose the one in `CryptoX\venv`.

### 3. MySQL (you must do this part)
Install **MySQL Community Server 8.x** (set a root password), then:
```powershell
mysql -u root -p
```
```sql
CREATE DATABASE cryptox CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'cryptox_user'@'localhost' IDENTIFIED BY 'YourStrongPassword1!';
GRANT ALL PRIVILEGES ON cryptox.* TO 'cryptox_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```
If `mysql` is not recognised, add `C:\Program Files\MySQL\MySQL Server 8.0\bin` to PATH and reopen the terminal.

### 4. Configure `.env` (you must do this part)
```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
notepad .env
```
Set `SECRET_KEY` (paste the generated value) and `DB_PASSWORD` (the MySQL password from step 3). Special characters in the password are handled. Optionally add a free CoinGecko demo key in `COINGECKO_API_KEY`; the app also works without one.

### 5. Create the tables
```powershell
cd backend
flask --app run db upgrade
```
(Alternative: run `database\schema.sql` in MySQL instead. Use one or the other.)

### 6. Demo user and start
```powershell
python seed.py        # creates demo / Demo@12345 (optional; or just register in the browser)
python run.py
```
Open **http://127.0.0.1:5000**. Check `http://127.0.0.1:5000/api/health` says `"database": "connected"`.
The pages load Bootstrap, Bootstrap Icons and Chart.js from a CDN, so you need an internet connection in the browser.

### 7. Run the tests
From the project root (`CryptoX`), with the venv active:
```powershell
cd ..
pytest -v
```
Tests use in-memory SQLite and never call CoinGecko, so they need neither MySQL nor internet.

### Quick start without MySQL (optional)
Set `DATABASE_URL=sqlite:///cryptox.db` in `.env`, then run steps 5-6. Handy for a first look; use MySQL for the real project.

### Postman
Import `postman/CryptoX.postman_collection.json`, run **Auth -> Login** first (Postman stores the session cookie), then the other requests. Endpoint documentation: `docs/API.md`.

---
## Configuration reference (`.env`)
| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs session cookies. Use a long random value. |
| `DB_USER/DB_PASSWORD/DB_HOST/DB_PORT/DB_NAME` | MySQL connection |
| `DATABASE_URL` | Optional full URL overriding the DB_* values |
| `COINGECKO_API_KEY` | Optional demo key (header `x-cg-demo-api-key`) |
| `COIN_LIMIT` | Number of coins tracked (default 20) |
| `CACHE_TTL_SECONDS` | Market data cache lifetime (default 60) |
| `STARTING_BALANCE` | Virtual cash for new users (default 100000.00) |

## Troubleshooting
- **`/api/health` shows `unavailable`**: wrong `DB_PASSWORD`, MySQL service (`MySQL80`) not running, or database/user not created. The terminal prints the exact error.
- **"Access denied" or auth plugin errors**: the `cryptography` package (already in requirements) handles MySQL 8 login; re-run `pip install -r backend\requirements.txt`.
- **Page shows "Sample data" badge**: CoinGecko was unreachable or rate-limited (free tier is limited). The app falls back automatically and retries after 30 s; adding an API key helps.
- **`flask` not found**: activate the venv first.
- **Port 5000 in use**: change the port in `backend/run.py`.

## Design notes (interview talking points)
- Application factory + blueprints; extensions in `extensions.py` to avoid circular imports.
- All money maths uses `Decimal` and `NUMERIC` columns; quantities are exact to 8 decimals; trade quantities travel as strings, never floats.
- Trades lock the portfolio row (`SELECT ... FOR UPDATE`) so concurrent orders cannot overspend.
- Failed orders are rolled back, then logged separately, so history never shows partial state.
- Sessions are cleared on login (prevents session fixation); cookies are `HttpOnly` + `SameSite=Lax`.
- Not included on purpose: CSRF tokens beyond SameSite, rate limiting, email verification, candlestick charts. Add these before any real deployment.

## What has been verified
See `docs/DEMO_CHECKLIST.md`. In short: 50 automated tests pass; migrations, seed and the full register/trade/monitor flow were run against a real MariaDB server over HTTP. Browser rendering of the pages and live CoinGecko calls could not be tested in the build environment: check these on your machine using the checklist.


