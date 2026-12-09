from flask import Blueprint, redirect, render_template

from ..services.auth_service import current_user, page_login_required

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def dashboard():
    return render_template("dashboard.html")


@pages_bp.get("/coin/<coin_id>")
def coin_detail(coin_id):
    return render_template("coin_detail.html", coin_id=coin_id)


@pages_bp.get("/watchlist")
@page_login_required
def watchlist():
    return render_template("watchlist.html")


@pages_bp.get("/portfolio")
@page_login_required
def portfolio():
    return render_template("portfolio.html")


@pages_bp.get("/trade")
@page_login_required
def trade():
    return render_template("trade.html")


@pages_bp.get("/transactions")
@page_login_required
def transactions():
    return render_template("transactions.html")


@pages_bp.get("/login")
def login():
    return redirect("/") if current_user() else render_template("auth/login.html")


@pages_bp.get("/register")
def register():
    return redirect("/") if current_user() else render_template("auth/register.html")
