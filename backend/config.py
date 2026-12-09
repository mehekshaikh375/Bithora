import os
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _build_mysql_uri() -> str:
    """Build the SQLAlchemy URI from parts; quote_plus escapes special characters in the password."""
    user = os.getenv("DB_USER", "cryptox_user")
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "cryptox")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}?charset=utf8mb4"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-insecure-key")
    # DATABASE_URL (optional) wins over the DB_* parts
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or _build_mysql_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    MIGRATIONS_DIR = str(PROJECT_ROOT / "database" / "migrations")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    COINGECKO_BASE_URL = os.getenv("COINGECKO_BASE_URL", "https://api.coingecko.com/api/v3")
    COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY", "")
    COINGECKO_TIMEOUT = float(os.getenv("COINGECKO_TIMEOUT", "8"))
    COIN_LIMIT = int(os.getenv("COIN_LIMIT", "20"))
    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "60"))

    STARTING_BALANCE = Decimal(os.getenv("STARTING_BALANCE", "100000.00"))
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"  # tests never touch real MySQL data
    SQLALCHEMY_ENGINE_OPTIONS = {}
    SECRET_KEY = "test-secret"


class ProductionConfig(Config):
    pass


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
