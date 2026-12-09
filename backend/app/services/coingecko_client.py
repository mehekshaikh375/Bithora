"""Thin HTTP client for CoinGecko. Any failure is raised as CoinGeckoError (never crashes the app)."""
import requests
from flask import current_app


class CoinGeckoError(Exception):
    pass


def _get(path: str, params: dict):
    cfg = current_app.config
    headers = {"Accept": "application/json"}
    if cfg["COINGECKO_API_KEY"]:
        headers["x-cg-demo-api-key"] = cfg["COINGECKO_API_KEY"]
    try:
        resp = requests.get(
            f"{cfg['COINGECKO_BASE_URL']}{path}", params=params, headers=headers, timeout=cfg["COINGECKO_TIMEOUT"]
        )
    except requests.RequestException as exc:
        raise CoinGeckoError(f"request failed: {exc.__class__.__name__}") from exc
    if resp.status_code == 429:
        raise CoinGeckoError("rate limited by CoinGecko (HTTP 429)")
    if not resp.ok:
        raise CoinGeckoError(f"CoinGecko returned HTTP {resp.status_code}")
    try:
        return resp.json()
    except ValueError as exc:
        raise CoinGeckoError("CoinGecko returned invalid JSON") from exc


def fetch_markets(limit: int) -> list:
    data = _get("/coins/markets", {
        "vs_currency": "usd", "order": "market_cap_desc", "per_page": limit, "page": 1,
        "sparkline": "false", "price_change_percentage": "1h,24h,7d,30d",
    })
    if not isinstance(data, list):
        raise CoinGeckoError("unexpected markets response")
    return data


def fetch_history(coin_id: str, days: int) -> list:
    data = _get(f"/coins/{coin_id}/market_chart", {"vs_currency": "usd", "days": days})
    prices = data.get("prices") if isinstance(data, dict) else None
    if not prices:
        raise CoinGeckoError("unexpected chart response")
    return prices
