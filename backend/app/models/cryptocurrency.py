from ..extensions import db, utcnow


class Cryptocurrency(db.Model):
    """Local reference row for a coin; market prices themselves come from CoinGecko."""

    __tablename__ = "cryptocurrencies"

    id = db.Column(db.Integer, primary_key=True)
    coingecko_id = db.Column(db.String(64), unique=True, nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
