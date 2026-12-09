from flask import Blueprint, jsonify, request

from ..services import market_service

market_bp = Blueprint("market", __name__)


@market_bp.get("/overview")
def overview():
    return jsonify(market_service.overview())


@market_bp.get("/coins")
def coins():
    return jsonify(market_service.list_coins(
        search=request.args.get("search", ""), sort=request.args.get("sort", "rank"),
        order=request.args.get("order", "asc")))


@market_bp.get("/coins/<coin_id>")
def coin(coin_id):
    return jsonify(coin=market_service.get_coin(coin_id))


@market_bp.get("/coins/<coin_id>/history")
def history(coin_id):
    return jsonify(market_service.get_history(coin_id, request.args.get("days", 7)))
