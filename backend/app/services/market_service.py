"""Market data: live CoinGecko -> cached copy -> bundled sample data. Always returns something."""
import json
import logging
import random
import time
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from flask import current_app
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Cryptocurrency
from ..utils.cache import cache
from ..utils.decimal_utils import to_decimal
from ..utils.errors import ApiError
from ..utils.validators import validate_coin_id
from . import coingecko_client
from .coingecko_client import CoinGeckoError

logger = logging.getLogger(__name__)
SAMPLE_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_market.json"
SORT_FIELDS = {"rank", "name", "price", "change_24h", "market_cap", "volume"}
VALID_DAYS = {1, 7, 30, 90, 365}
COOLDOWN_SECONDS = 30  # after a CoinGecko failure, skip live calls briefly


def _normalize(raw: dict) -> dict:
    def g(*keys):
        for key in keys:
            if raw.get(key) is not None:
                return raw[key]
        return None

    return {
        "id": raw["id"], "symbol": str(raw.get("symbol", "")).upper(), "name": raw.get("name", raw["id"]),
        "rank": raw.get("market_cap_rank"), "price": g("current_price"), "market_cap": g("market_cap"),
        "volume": g("total_volume"), "high_24h": g("high_24h"), "low_24h": g("low_24h"),
        "change_1h": g("price_change_percentage_1h_in_currency"),
        "change_24h": g("price_change_percentage_24h_in_currency", "price_change_percentage_24h"),
        "change_7d": g("price_change_percentage_7d_in_currency"),
        "change_30d": g("price_change_percentage_30d_in_currency"),
    }


@lru_cache(maxsize=1)
def _sample_coins() -> tuple:
    with open(SAMPLE_PATH, encoding="utf-8") as fh:
        return tuple(_normalize(c) for c in json.load(fh))


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_markets() -> dict:
    """{'coins': [...], 'source': 'live'|'stale'|'sample', 'updated_at': iso}"""
    fresh = cache.get("markets")
    if fresh:
        return fresh
    limit, ttl = current_app.config["COIN_LIMIT"], current_app.config["CACHE_TTL_SECONDS"]
    if not cache.get("cg_down"):
        try:
            coins = [_normalize(c) for c in coingecko_client.fetch_markets(limit)][:limit]
            if not coins:
                raise CoinGeckoError("empty markets response")
            result = {"coins": coins, "source": "live", "updated_at": _now_iso()}
            cache.set("markets", result, ttl)
            cache.set("markets_last_good", result, 24 * 3600)
            return result
        except (CoinGeckoError, KeyError, TypeError, ValueError) as exc:
            logger.warning("CoinGecko unavailable, using fallback data: %s", exc)
            cache.set("cg_down", True, COOLDOWN_SECONDS)
    stale = cache.get("markets_last_good")
    if stale:
        return {**stale, "source": "stale"}
    return {"coins": list(_sample_coins())[:limit], "source": "sample", "updated_at": _now_iso()}


def list_coins(search: str = "", sort: str = "rank", order: str = "asc") -> dict:
    if sort not in SORT_FIELDS:
        raise ApiError(f"sort must be one of: {', '.join(sorted(SORT_FIELDS))}", 400)
    if order not in ("asc", "desc"):
        raise ApiError("order must be asc or desc", 400)
    data = get_markets()
    coins = data["coins"]
    term = search.strip().lower()
    if term:
        coins = [c for c in coins if term in c["name"].lower() or term in c["symbol"].lower()]
    key = "rank" if sort == "rank" else sort
    present = [c for c in coins if c.get(key) is not None]
    missing = [c for c in coins if c.get(key) is None]
    present.sort(key=lambda c: c[key].lower() if isinstance(c[key], str) else c[key], reverse=(order == "desc"))
    return {"coins": present + missing, "source": data["source"], "updated_at": data["updated_at"],
            "total_tracked": len(data["coins"])}


def overview() -> dict:
    data = get_markets()
    coins = data["coins"]
    movers = [c for c in coins if c["change_24h"] is not None]
    movers.sort(key=lambda c: c["change_24h"], reverse=True)
    return {
        "total_tracked": len(coins), "source": data["source"], "updated_at": data["updated_at"],
        "market_cap_total": sum(c["market_cap"] or 0 for c in coins),
        "volume_total": sum(c["volume"] or 0 for c in coins),
        "top_gainers": movers[:3], "top_losers": list(reversed(movers[-3:])),
    }


def get_coin(coin_id: str) -> dict:
    coin_id = validate_coin_id(coin_id)
    for coin in get_markets()["coins"]:
        if coin["id"] == coin_id:
            return coin
    raise ApiError(f"Coin '{coin_id}' is not in the tracked top-{current_app.config['COIN_LIMIT']} list", 404)


def get_price(coin: dict) -> Decimal:
    if coin.get("price") is None:
        raise ApiError(f"No price is currently available for {coin['name']}", 503)
    price = to_decimal(coin["price"])
    if price <= 0:
        raise ApiError(f"No valid price is currently available for {coin['name']}", 503)
    return price


def _synthetic_history(coin_id: str, days: int, end_price: float) -> list:
    """Deterministic random walk ending at the current price (used only when CoinGecko is unavailable)."""
    rng = random.Random(f"{coin_id}:{days}")
    points = 48 if days == 1 else 90
    step_ms = days * 86_400_000 // points
    now_ms = int(time.time() * 1000)
    vol = 0.004 if days == 1 else 0.012
    prices, price = [], end_price
    for i in range(points):
        prices.append([now_ms - i * step_ms, price])
        price = price / (1 + rng.gauss(0, vol))
    prices.reverse()
    return prices


def get_history(coin_id: str, days) -> dict:
    try:
        days = int(days)
    except (TypeError, ValueError):
        raise ApiError("days must be one of 1, 7, 30, 90, 365", 400) from None
    if days not in VALID_DAYS:
        raise ApiError("days must be one of 1, 7, 30, 90, 365", 400)
    coin = get_coin(coin_id)
    key = f"hist:{coin['id']}:{days}"
    cached = cache.get(key)
    if cached:
        return cached
    if not cache.get("cg_down"):
        try:
            prices = coingecko_client.fetch_history(coin["id"], days)
            result = {"coin_id": coin["id"], "days": days, "source": "live", "prices": prices}
            cache.set(key, result, 300)
            return result
        except CoinGeckoError as exc:
            logger.warning("History fallback for %s: %s", coin["id"], exc)
            cache.set("cg_down", True, COOLDOWN_SECONDS)
    price = float(get_price(coin))
    return {"coin_id": coin["id"], "days": days, "source": "sample",
            "prices": _synthetic_history(coin["id"], days, price)}


def get_or_create_crypto(coin: dict) -> Cryptocurrency:
    """Local reference row used by foreign keys. Caller commits."""
    crypto = Cryptocurrency.query.filter_by(coingecko_id=coin["id"]).first()
    if crypto:
        return crypto
    try:
        with db.session.begin_nested():
            crypto = Cryptocurrency(coingecko_id=coin["id"], symbol=coin["symbol"], name=coin["name"])
            db.session.add(crypto)
        return crypto
    except IntegrityError:  # created concurrently by another request
        return Cryptocurrency.query.filter_by(coingecko_id=coin["id"]).one()
