from flask import Flask


def register_blueprints(app: Flask) -> None:
    from .auth import auth_bp
    from .health import health_bp
    from .market import market_bp
    from .pages import pages_bp
    from .portfolio import portfolio_bp
    from .trading import trading_bp
    from .watchlist import watchlist_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(market_bp, url_prefix="/api/market")
    app.register_blueprint(watchlist_bp, url_prefix="/api/watchlist")
    app.register_blueprint(portfolio_bp, url_prefix="/api/portfolio")
    app.register_blueprint(trading_bp, url_prefix="/api")
