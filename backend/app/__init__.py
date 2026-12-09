import os
from pathlib import Path

from flask import Flask
from sqlalchemy.exc import SQLAlchemyError

from config import config_by_name

from .extensions import db, migrate
from .routes import register_blueprints
from .utils.errors import register_error_handlers

# CryptoX/frontend, resolved relative to CryptoX/backend/app/__init__.py
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"


def create_app(config_name: str | None = None) -> Flask:
    config_name = config_name or os.getenv("APP_ENV", "development")

    app = Flask(
        __name__,
        template_folder=str(FRONTEND_DIR / "templates"),
        static_folder=str(FRONTEND_DIR / "static"),
    )
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    from . import models  # noqa: F401  (registers tables with SQLAlchemy / Alembic)

    migrate.init_app(app, db, directory=app.config["MIGRATIONS_DIR"])

    register_blueprints(app)
    register_error_handlers(app)

    @app.context_processor
    def inject_user():
        from .services.auth_service import current_user

        try:
            return {"current_user": current_user()}
        except SQLAlchemyError:  # e.g. tables not migrated yet: still render the page
            db.session.rollback()
            return {"current_user": None}

    return app
