from decimal import Decimal

from ..extensions import db, utcnow


class Portfolio(db.Model):
    __tablename__ = "portfolios"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    cash_balance = db.Column(db.Numeric(20, 2), nullable=False, default=Decimal("0.00"))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="portfolio")
    holdings = db.relationship("PortfolioHolding", back_populates="portfolio", cascade="all, delete-orphan")


class PortfolioHolding(db.Model):
    __tablename__ = "portfolio_holdings"
    __table_args__ = (db.UniqueConstraint("portfolio_id", "crypto_id", name="uq_holdings_portfolio_crypto"),)

    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey("portfolios.id", ondelete="CASCADE"), nullable=False)
    crypto_id = db.Column(db.Integer, db.ForeignKey("cryptocurrencies.id"), nullable=False)
    quantity = db.Column(db.Numeric(28, 10), nullable=False)
    avg_buy_price = db.Column(db.Numeric(28, 10), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    portfolio = db.relationship("Portfolio", back_populates="holdings")
    crypto = db.relationship("Cryptocurrency")
