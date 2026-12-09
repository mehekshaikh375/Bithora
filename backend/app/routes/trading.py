from flask import Blueprint, jsonify, request

from ..services import trading_service
from ..services.auth_service import api_login_required, current_user
from ..utils.validators import json_body

trading_bp = Blueprint("trading", __name__)


def _trade(side: str):
    data = json_body()
    result = trading_service.execute_trade(current_user().id, str(data.get("coin_id", "")).strip().lower(),
                                           side, data.get("quantity"))
    verb = "Bought" if side == "buy" else "Sold"
    t = result["transaction"]
    result["message"] = f"{verb} {t['quantity'].normalize():f} {t['symbol']} (simulated)"
    return jsonify(result), 201


@trading_bp.post("/trade/buy")
@api_login_required
def buy():
    return _trade("buy")


@trading_bp.post("/trade/sell")
@api_login_required
def sell():
    return _trade("sell")


@trading_bp.get("/transactions")
@api_login_required
def transactions():
    return jsonify(transactions=trading_service.list_transactions(
        current_user().id, request.args.get("coin_id"), request.args.get("type"), request.args.get("status")))


@trading_bp.get("/transactions/summary")
@api_login_required
def summary():
    return jsonify(trading_service.monitoring_summary(current_user().id))
