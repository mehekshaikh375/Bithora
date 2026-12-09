from flask import Blueprint, jsonify

from ..services import watchlist_service
from ..services.auth_service import api_login_required, current_user
from ..utils.validators import json_body, validate_coin_id

watchlist_bp = Blueprint("watchlist", __name__)


@watchlist_bp.get("")
@api_login_required
def list_items():
    return jsonify(coins=watchlist_service.list_watchlist(current_user().id))


@watchlist_bp.post("")
@api_login_required
def add():
    coin_id = validate_coin_id(json_body().get("coin_id"))
    coin = watchlist_service.add_to_watchlist(current_user().id, coin_id)
    return jsonify(message=f"{coin['name']} added to watchlist", coin=coin), 201


@watchlist_bp.delete("/<coin_id>")
@api_login_required
def remove(coin_id):
    watchlist_service.remove_from_watchlist(current_user().id, coin_id)
    return jsonify(message="Removed from watchlist")
