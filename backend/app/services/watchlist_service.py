from ..extensions import db
from ..models import Cryptocurrency, WatchlistItem
from ..utils.errors import ApiError
from . import market_service


def list_watchlist(user_id: int) -> list:
    items = (WatchlistItem.query.filter_by(user_id=user_id).join(Cryptocurrency)
             .order_by(WatchlistItem.created_at.desc()).all())
    by_id = {c["id"]: c for c in market_service.get_markets()["coins"]}
    result = []
    for item in items:
        coin = by_id.get(item.crypto.coingecko_id)
        result.append(coin or {"id": item.crypto.coingecko_id, "symbol": item.crypto.symbol,
                               "name": item.crypto.name, "price": None, "change_24h": None,
                               "market_cap": None, "volume": None})
    return result


def add_to_watchlist(user_id: int, coin_id: str) -> dict:
    coin = market_service.get_coin(coin_id)
    crypto = market_service.get_or_create_crypto(coin)
    db.session.flush()
    if WatchlistItem.query.filter_by(user_id=user_id, crypto_id=crypto.id).first():
        raise ApiError(f"{coin['name']} is already in your watchlist", 409)
    db.session.add(WatchlistItem(user_id=user_id, crypto_id=crypto.id))
    db.session.commit()
    return coin


def remove_from_watchlist(user_id: int, coin_id: str) -> None:
    coin_id = coin_id.strip().lower()
    item = (WatchlistItem.query.filter_by(user_id=user_id).join(Cryptocurrency)
            .filter(Cryptocurrency.coingecko_id == coin_id).first())
    if not item:
        raise ApiError("Coin is not in your watchlist", 404)
    db.session.delete(item)
    db.session.commit()
