import logging

from flask import Flask, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

from ..extensions import db

logger = logging.getLogger(__name__)


class ApiError(Exception):
    """Raise anywhere in a service/route to return a clean JSON error."""

    def __init__(self, message: str, status: int = 400, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.details = details


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError):
        body = {"error": "Error", "message": error.message}
        if error.details:
            body["details"] = error.details
        return jsonify(body), error.status

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        if request.path.startswith("/api/"):
            return jsonify(error=error.name, message=error.description), error.code
        return error  # normal pages keep Flask's default error page

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error: SQLAlchemyError):
        """Database down / misconfigured: clear 503 instead of a stack trace."""
        db.session.rollback()
        logger.error("Database error: %s", error)
        message = "The database is unavailable. Check that MySQL is running and your .env settings are correct."
        if request.path.startswith("/api/"):
            return jsonify(error="Service Unavailable", message=message), 503
        return message, 503
