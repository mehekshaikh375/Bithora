import logging

from flask import Blueprint, jsonify
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from ..extensions import db

health_bp = Blueprint("health", __name__)
logger = logging.getLogger(__name__)


@health_bp.get("/health")
def health():
    """200 if the app and database are reachable, 503 otherwise."""
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify(status="ok", database="connected"), 200
    except SQLAlchemyError:
        logger.exception("Database health check failed")
        return jsonify(status="degraded", database="unavailable"), 503
