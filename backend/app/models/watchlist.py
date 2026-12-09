from ..extensions import db, utcnow


class WatchlistItem(db.Model):
    __tablename__ = "watchlists"
    __table_args__ = (db.UniqueConstraint("user_id", "crypto_id", name="uq_watchlists_user_crypto"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    crypto_id = db.Column(db.Integer, db.ForeignKey("cryptocurrencies.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="watchlist_items")
    crypto = db.relationship("Cryptocurrency")
