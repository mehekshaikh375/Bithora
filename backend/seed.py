"""Create a demo account: python seed.py  ->  demo / Demo@12345"""
from app import create_app
from app.extensions import db
from app.models import User
from app.services.auth_service import register_user

app = create_app()
with app.app_context():
    if User.query.filter_by(username="demo").first():
        print("Demo user already exists.")
    else:
        register_user("demo", "demo@example.com", "Demo@12345")
        print("Created demo user: demo / Demo@12345 (virtual cash: $100,000)")
