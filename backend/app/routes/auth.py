from flask import Blueprint, jsonify

from ..services import auth_service
from ..utils.errors import ApiError
from ..utils.validators import json_body, validate_login, validate_register

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    username, email, password = validate_register(json_body())
    user = auth_service.register_user(username, email, password)
    auth_service.login_user(user)
    return jsonify(user=user.to_dict()), 201


@auth_bp.post("/login")
def login():
    identifier, password = validate_login(json_body())
    user = auth_service.authenticate(identifier, password)
    auth_service.login_user(user)
    return jsonify(user=user.to_dict())


@auth_bp.post("/logout")
def logout():
    auth_service.logout_user()
    return jsonify(message="Logged out")


@auth_bp.get("/me")
def me():
    user = auth_service.current_user()
    if user is None:
        raise ApiError("Authentication required", 401)
    return jsonify(user=user.to_dict())
