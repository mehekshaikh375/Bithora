from ..extensions import db, utcnow


class Transaction(db.Model):
    """Every simulated order attempt, successful or failed (the monitoring section reads this)."""

    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    crypto_id = db.Column(db.Integer, db.ForeignKey("cryptocurrencies.id"), nullable=False)
    type = db.Column(db.String(4), nullable=False)               # buy | sell
    quantity = db.Column(db.Numeric(28, 10), nullable=False)
    price = db.Column(db.Numeric(28, 10), nullable=False)
    total = db.Column(db.Numeric(20, 2), nullable=False)
    realized_pnl = db.Column(db.Numeric(20, 2), nullable=True)   # sells only
    status = db.Column(db.String(10), nullable=False, default="success")  # success | failed
    failure_reason = db.Column(db.String(255), nullable=True)
    simulated = db.Column(db.Boolean, nullable=False, default=True, server_default=db.true())
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="transactions")
    crypto = db.relationship("Cryptocurrency")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "coin_id": self.crypto.coingecko_id,
            "symbol": self.crypto.symbol,
            "name": self.crypto.name,
            "type": self.type,
            "quantity": self.quantity,
            "price": self.price,
            "total": self.total,
            "realized_pnl": self.realized_pnl,
            "status": self.status,
            "failure_reason": self.failure_reason,
            "simulated": self.simulated,
            "created_at": self.created_at.isoformat() + "Z",
        }
