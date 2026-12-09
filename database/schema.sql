-- CryptoX MySQL schema (generated from the SQLAlchemy models; equivalent to the Alembic migration).
-- Use EITHER this file OR `flask db upgrade`, not both.

CREATE DATABASE IF NOT EXISTS cryptox CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE cryptox;

CREATE TABLE cryptocurrencies (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	coingecko_id VARCHAR(64) NOT NULL, 
	symbol VARCHAR(20) NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_cryptocurrencies PRIMARY KEY (id), 
	CONSTRAINT uq_cryptocurrencies_coingecko_id UNIQUE (coingecko_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	username VARCHAR(50) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_users PRIMARY KEY (id), 
	CONSTRAINT uq_users_username UNIQUE (username), 
	CONSTRAINT uq_users_email UNIQUE (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE portfolios (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	cash_balance NUMERIC(20, 2) NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_portfolios PRIMARY KEY (id), 
	CONSTRAINT uq_portfolios_user_id UNIQUE (user_id), 
	CONSTRAINT fk_portfolios_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE transactions (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	crypto_id INTEGER NOT NULL, 
	type VARCHAR(4) NOT NULL, 
	quantity NUMERIC(28, 10) NOT NULL, 
	price NUMERIC(28, 10) NOT NULL, 
	total NUMERIC(20, 2) NOT NULL, 
	realized_pnl NUMERIC(20, 2), 
	status VARCHAR(10) NOT NULL, 
	failure_reason VARCHAR(255), 
	simulated BOOL NOT NULL DEFAULT true, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_transactions PRIMARY KEY (id), 
	CONSTRAINT fk_transactions_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	CONSTRAINT fk_transactions_crypto_id_cryptocurrencies FOREIGN KEY(crypto_id) REFERENCES cryptocurrencies (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE watchlists (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	crypto_id INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_watchlists PRIMARY KEY (id), 
	CONSTRAINT uq_watchlists_user_crypto UNIQUE (user_id, crypto_id), 
	CONSTRAINT fk_watchlists_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	CONSTRAINT fk_watchlists_crypto_id_cryptocurrencies FOREIGN KEY(crypto_id) REFERENCES cryptocurrencies (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE portfolio_holdings (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	portfolio_id INTEGER NOT NULL, 
	crypto_id INTEGER NOT NULL, 
	quantity NUMERIC(28, 10) NOT NULL, 
	avg_buy_price NUMERIC(28, 10) NOT NULL, 
	updated_at DATETIME NOT NULL, 
	CONSTRAINT pk_portfolio_holdings PRIMARY KEY (id), 
	CONSTRAINT uq_holdings_portfolio_crypto UNIQUE (portfolio_id, crypto_id), 
	CONSTRAINT fk_portfolio_holdings_portfolio_id_portfolios FOREIGN KEY(portfolio_id) REFERENCES portfolios (id) ON DELETE CASCADE, 
	CONSTRAINT fk_portfolio_holdings_crypto_id_cryptocurrencies FOREIGN KEY(crypto_id) REFERENCES cryptocurrencies (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
