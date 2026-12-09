# Bithora – Cryptocurrency Market & Simulated Portfolio Dashboard

Bithora is a responsive cryptocurrency dashboard built using **Python, Flask, MySQL, SQLAlchemy, Bootstrap 5, and Chart.js**, with live cryptocurrency market data from the CoinGecko API.

The platform allows users to explore cryptocurrency markets, manage watchlists, simulate trades, and monitor their virtual investment portfolios.

**Note:** This is a demonstration project. All trading is simulated using virtual money. No real transactions take place.

## Features

- **Market Overview:** View the top 20 cryptocurrencies, prices, market capitalization, trading volume, and price changes.
- **Coin Details:** Explore cryptocurrency performance, price history, and interactive charts.
- **Watchlist:** Save and manage favourite cryptocurrencies.
- **Simulated Trading:** Buy and sell cryptocurrencies using virtual funds.
- **Portfolio Dashboard:** Track holdings, available balance, investments, and profit or loss.
- **Transaction History:** Monitor successful and failed simulated trades.
- **User Authentication:** Secure registration, login, and password hashing.
- **Market Data Fallback:** Uses cached and sample data when the CoinGecko API is unavailable.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | MySQL, SQLAlchemy |
| Frontend | HTML, CSS, Bootstrap 5, JavaScript |
| Charts | Chart.js |
| API | CoinGecko API |
| Database Migrations | Flask-Migrate, Alembic |
| Testing | Pytest |

## Project Structure

```text
Bithora/
├── backend/
├── frontend/
├── database/
├── tests/
├── postman/
├── docs/
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

1. Clone the repository:

   ```bash
   git clone https://github.com/mehekshaikh375/Bithora.git
   cd Bithora
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r backend/requirements.txt
   ```

4. Configure your `.env` file with the required database credentials and secret key.

5. Create the database and run migrations:

   ```bash
   cd backend
   flask --app run db upgrade
   ```

6. Start the application:

   ```bash
   python run.py
   ```

7. Open `http://127.0.0.1:5000` in your browser.

## Testing

Run the automated test suite:

```bash
pytest -v
```

## Future Improvements

- Enhanced security and rate limiting.
- More advanced cryptocurrency charts.
- Improved portfolio analytics.
- Additional market indicators.

---

**Bithora** – Explore the crypto market. Practice trading. Understand your portfolio.