from functools import wraps

from flask import current_app, redirect, request, session, url_for
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models import Portfolio, User
from ..utils.decimal_utils import money
from ..utils.errors import ApiError


def register_user(username: str, email: str, password: str) -> User:
    if User.query.filter(func.lower(User.username) == username.lower()).first():
        raise ApiError("Username is already taken", 409)
    if User.query.filter_by(email=email).first():
        raise ApiError("Email is already registered", 409)
    user = User(username=username, email=email, password_hash=generate_password_hash(password))
    user.portfolio = Portfolio(cash_balance=money(current_app.config["STARTING_BALANCE"]))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ApiError("Username or email already exists", 409) from None
    return user


def authenticate(identifier: str, password: str) -> User:
    user = User.query.filter(
        (func.lower(User.username) == identifier.lower()) | (User.email == identifier.lower())
    ).first()
    if not user or not check_password_hash(user.password_hash, password):
        raise ApiError("Invalid username/email or password", 401)
    return user


def login_user(user: User) -> None:
    session.clear()  # prevents session fixation
    session["user_id"] = user.id
    request.environ.pop("cryptox.user", None)


def logout_user() -> None:
    session.clear()
    request.environ.pop("cryptox.user", None)


def current_user() -> User | None:
    # Cached per request (request.environ is request-scoped, unlike g in some nested-context setups).
    if "cryptox.user" not in request.environ:
        user_id = session.get("user_id")
        request.environ["cryptox.user"] = db.session.get(User, user_id) if user_id else None
    return request.environ["cryptox.user"]


def api_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            raise ApiError("Authentication required", 401)
        return fn(*args, **kwargs)

    return wrapper


def page_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return redirect(url_for("pages.login", next=request.path))
        return fn(*args, **kwargs)

    return wrapper
