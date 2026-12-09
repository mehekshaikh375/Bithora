"""Simulated trading. Virtual cash only; all maths in Decimal; every attempt is recorded."""
import logging
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError

from ..extensions import db
from ..models import Cryptocurrency, Portfolio, PortfolioHolding, Transaction
from ..utils.decimal_utils import money, price_precision
from ..utils.errors import ApiError
from ..utils.validators import parse_quantity
from . import market_service

logger = logging.getLogger(__name__)
ZERO = Decimal("0")


def _record_failure(user_id, crypto_id, side, qty, price, reason, status_code=422):
    """Roll back any partial work, store the failed attempt, then raise."""
    db.session.rollback()
    db.session.add(Transaction(user_id=user_id, crypto_id=crypto_id, type=side, quantity=qty, price=price,
                               total=money(qty * price), status="failed", failure_reason=reason[:255]))
    db.session.commit()
    raise ApiError(reason, status_code)


def execute_trade(user_id: int, coin_id: str, side: str, raw_quantity) -> dict:
    coin = market_service.get_coin(coin_id)           # 404 for unknown coins (not logged)
    price = market_service.get_price(coin)            # 503 if no price
    crypto = market_service.get_or_create_crypto(coin)
    db.session.commit()
    crypto_id = crypto.id

    try:
        qty = parse_quantity(raw_quantity)
    except ApiError as exc:
        _record_failure(user_id, crypto_id, side, ZERO, price, exc.message, exc.status)

    total = money(qty * price)
    if total <= 0:
        _record_failure(user_id, crypto_id, side, qty, price, "Order value is too small (rounds to $0.00)")

    # Row locks (SELECT ... FOR UPDATE on MySQL) stop two simultaneous orders overspending.
    portfolio = Portfolio.query.filter_by(user_id=user_id).with_for_update().one()
    holding = (PortfolioHolding.query.filter_by(portfolio_id=portfolio.id, crypto_id=crypto_id)
               .with_for_update().first())
    realized = None

    if side == "buy":
        if total > portfolio.cash_balance:
            _record_failure(user_id, crypto_id, side, qty, price,
                            f"Insufficient virtual cash: order costs ${total:,.2f}, "
                            f"available ${portfolio.cash_balance:,.2f}")
        portfolio.cash_balance -= total
        if holding:
            new_qty = holding.quantity + qty
            holding.avg_buy_price = price_precision(
                (holding.quantity * holding.avg_buy_price + qty * price) / new_qty)
            holding.quantity = new_qty
        else:
            db.session.add(PortfolioHolding(portfolio_id=portfolio.id, crypto_id=crypto_id,
                                            quantity=qty, avg_buy_price=price_precision(price)))
    else:
        owned = holding.quantity if holding else ZERO
        if qty > owned:
            _record_failure(user_id, crypto_id, side, qty, price,
                            f"Cannot sell {qty.normalize():f} {coin['symbol']}: you own {owned.normalize():f}")
        realized = money((price - holding.avg_buy_price) * qty)
        portfolio.cash_balance += total
        holding.quantity -= qty
        if holding.quantity == 0:
            db.session.delete(holding)

    txn = Transaction(user_id=user_id, crypto_id=crypto_id, type=side, quantity=qty,
                      price=price_precision(price), total=total, realized_pnl=realized, status="success")
    db.session.add(txn)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        logger.exception("Trade commit failed")
        raise ApiError("Could not save the transaction, please try again", 500) from None
    return {"transaction": txn.to_dict(), "cash_balance": portfolio.cash_balance,
            "price_source": market_service.get_markets()["source"]}


def _filtered(user_id, coin_id=None, side=None, status=None):
    if side not in (None, "", "buy", "sell"):
        raise ApiError("type must be buy or sell", 400)
    if status not in (None, "", "success", "failed"):
        raise ApiError("status must be success or failed", 400)
    q = Transaction.query.filter_by(user_id=user_id).join(Cryptocurrency, Transaction.crypto_id == Cryptocurrency.id)
    if coin_id:
        q = q.filter(Cryptocurrency.coingecko_id == coin_id.strip().lower())
    if side:
        q = q.filter(Transaction.type == side)
    if status:
        q = q.filter(Transaction.status == status)
    return q


def list_transactions(user_id, coin_id=None, side=None, status=None, limit=200) -> list:
    rows = _filtered(user_id, coin_id, side, status).order_by(Transaction.created_at.desc(), Transaction.id.desc()).limit(limit)
    return [t.to_dict() for t in rows]


def monitoring_summary(user_id: int) -> dict:
    rows = (db.session.query(Transaction.status, Transaction.type, func.count(), func.coalesce(func.sum(Transaction.total), 0))
            .filter(Transaction.user_id == user_id).group_by(Transaction.status, Transaction.type).all())
    s = {"successful": 0, "failed": 0, "buys": 0, "sells": 0, "volume": Decimal("0.00")}
    for status, side, count, total in rows:
        if status == "success":
            s["successful"] += count
            s["buys" if side == "buy" else "sells"] += count
            s["volume"] += Decimal(str(total))
        else:
            s["failed"] += count
    attempts = s["successful"] + s["failed"]
    s["simulated"] = attempts  # every order is simulated (virtual funds only)
    s["success_rate"] = money(Decimal(s["successful"]) / attempts * 100) if attempts else Decimal("0.00")
    s["volume"] = money(s["volume"])
    return s
