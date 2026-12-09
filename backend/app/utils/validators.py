import re

from flask import request

from .decimal_utils import MAX_QUANTITY, quantity, to_decimal
from .errors import ApiError

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
COIN_ID_RE = re.compile(r"^[a-z0-9-]{1,64}$")


def json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object", 400)
    return data


def validate_register(data: dict) -> tuple[str, str, str]:
    username = str(data.get("username", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    errors = {}
    if not USERNAME_RE.match(username):
        errors["username"] = "3-30 characters: letters, numbers, underscore"
    if not EMAIL_RE.match(email) or len(email) > 120:
        errors["email"] = "Enter a valid email address"
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        errors["password"] = "At least 8 characters, with a letter and a number"
    if errors:
        raise ApiError("Validation failed", 400, errors)
    return username, email, password


def validate_login(data: dict) -> tuple[str, str]:
    identifier = str(data.get("identifier", data.get("username", ""))).strip()
    password = str(data.get("password", ""))
    if not identifier or not password:
        raise ApiError("Username/email and password are required", 400)
    return identifier, password


def validate_coin_id(coin_id) -> str:
    coin_id = str(coin_id or "").strip().lower()
    if not COIN_ID_RE.match(coin_id):
        raise ApiError("Invalid coin id", 400)
    return coin_id


def parse_quantity(raw):
    """Positive Decimal, at most 8 decimal places of precision, within sane limits."""
    try:
        value = to_decimal(raw)
    except ValueError:
        raise ApiError("Quantity must be a number", 400) from None
    if value > MAX_QUANTITY:
        raise ApiError("Quantity is too large", 400)
    value = quantity(value)
    if value <= 0:
        raise ApiError("Quantity must be greater than zero (max 8 decimal places)", 400)
    return value
