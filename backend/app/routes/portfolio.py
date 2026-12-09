from flask import Blueprint, jsonify

from ..services import portfolio_service
from ..services.auth_service import api_login_required, current_user

portfolio_bp = Blueprint("portfolio", __name__)


@portfolio_bp.get("")
@api_login_required
def summary():
    return jsonify(portfolio_service.get_summary(current_user().id))
