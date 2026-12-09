from decimal import Decimal

from flask import current_app
from sqlalchemy import func

from ..extensions import db
from ..models import Cryptocurrency, Portfolio, PortfolioHolding, Transaction
from ..utils.decimal_utils import money, to_decimal
from . import market_service

ZERO = Decimal("0.00")


def _pct(numerator: Decimal, denominator: Decimal) -> Decimal:
    return money(numerator / denominator * 100) if denominator > 0 else ZERO


def get_summary(user_id: int) -> dict:
    portfolio = Portfolio.query.filter_by(user_id=user_id).one()
    markets = market_service.get_markets()
    prices = {c["id"]: c["price"] for c in markets["coins"]}

    holdings, invested, holdings_value = [], ZERO, ZERO
    rows = (PortfolioHolding.query.filter_by(portfolio_id=portfolio.id).join(Cryptocurrency)
            .order_by(Cryptocurrency.name).all())
    for h in rows:
        live = prices.get(h.crypto.coingecko_id)
        price = to_decimal(live) if live is not None else h.avg_buy_price  # no price -> value at cost
        cost, value = money(h.quantity * h.avg_buy_price), money(h.quantity * price)
        invested += cost
        holdings_value += value
        holdings.append({
            "coin_id": h.crypto.coingecko_id, "symbol": h.crypto.symbol, "name": h.crypto.name,
            "quantity": h.quantity, "avg_buy_price": h.avg_buy_price, "current_price": price,
            "price_available": live is not None, "invested": cost, "value": value,
            "pnl": value - cost, "pnl_pct": _pct(value - cost, cost),
        })

    realized = db.session.query(func.coalesce(func.sum(Transaction.realized_pnl), 0)).filter(
        Transaction.user_id == user_id, Transaction.status == "success", Transaction.type == "sell"
    ).scalar()
    realized = money(to_decimal(realized))
    unrealized = holdings_value - invested
    starting = money(current_app.config["STARTING_BALANCE"])
    total_value = portfolio.cash_balance + holdings_value
    allocation = [{"label": h["symbol"], "value": h["value"]} for h in holdings]
    allocation.append({"label": "Cash", "value": portfolio.cash_balance})
    return {
        "cash_balance": portfolio.cash_balance, "starting_balance": starting,
        "total_invested": invested, "holdings_value": holdings_value, "total_value": total_value,
        "unrealized_pnl": unrealized, "realized_pnl": realized, "total_pnl": unrealized + realized,
        "total_pnl_pct": _pct(total_value - starting, starting),
        "holdings": holdings, "allocation": allocation, "price_source": markets["source"],
    }
