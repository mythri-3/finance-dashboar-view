import os
import json
from datetime import datetime
from flask import Flask, request, redirect, url_for, session
from flask_migrate import Migrate
from sqlalchemy import inspect, text
from models import db
from config import Config
from routes.dashboard import dashboard_bp
from routes.transactions import transactions_bp
from routes.categories import categories_bp
from routes.reports import reports_bp
from routes.auth import auth_bp
from routes.api import api_bp
from models.category import Category


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(Config)
    db.init_app(app)
    Migrate(app, db)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(api_bp)

    @app.before_request
    def require_login():
        allowed_endpoints = {'auth.login', 'auth.register', 'static'}
        if request.endpoint not in allowed_endpoints and not session.get('user_id'):
            return redirect(url_for('auth.login'))

    @app.template_filter('currency')
    def currency_filter(value):
        if value is None:
            return '$0.00'
        return f"${float(value):,.2f}"

    @app.template_filter('date_fmt')
    def date_filter(value):
        if value is None:
            return ''
        return value.strftime('%b %d, %Y')

    def seed_default_categories():
        if Category.query.first() is None:
            default_categories = [
                {'name': 'Salary', 'type': 'income', 'color': '#10B981', 'icon': 'wallet'},
                {'name': 'Freelance', 'type': 'income', 'color': '#3B82F6', 'icon': 'briefcase'},
                {'name': 'Investment', 'type': 'income', 'color': '#8B5CF6', 'icon': 'trending-up'},
                {'name': 'Other Income', 'type': 'income', 'color': '#F59E0B', 'icon': 'gift'},
                {'name': 'Food', 'type': 'expense', 'color': '#EF4444', 'icon': 'coffee'},
                {'name': 'Transport', 'type': 'expense', 'color': '#F97316', 'icon': 'truck'},
                {'name': 'Housing', 'type': 'expense', 'color': '#EC4899', 'icon': 'home'},
                {'name': 'Entertainment', 'type': 'expense', 'color': '#06B6D4', 'icon': 'film'},
                {'name': 'Health', 'type': 'expense', 'color': '#84CC16', 'icon': 'heart-pulse'},
                {'name': 'Shopping', 'type': 'expense', 'color': '#A855F7', 'icon': 'shopping-bag'},
                {'name': 'Utilities', 'type': 'expense', 'color': '#14B8A6', 'icon': 'plug'},
                {'name': 'Other', 'type': 'expense', 'color': '#6B7280', 'icon': 'layers'},
            ]
            for item in default_categories:
                category = Category(**item)
                db.session.add(category)
            db.session.commit()

    with app.app_context():
        inspector = inspect(db.engine)
        existing_tables = inspector.get_table_names()
        required_tables = {'categories', 'transactions', 'transaction_audits', 'users'}
        if not required_tables.issubset(existing_tables):
            db.create_all()
        else:
            # Ensure soft delete columns exist if table schema is older than current models
            result = db.session.execute(text("SELECT column_name FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'transactions'"))
            column_names = {row[0] for row in result}
            missing_columns = []
            if 'is_deleted' not in column_names:
                missing_columns.append("ALTER TABLE transactions ADD COLUMN is_deleted BOOLEAN NOT NULL DEFAULT FALSE")
            if 'deleted_at' not in column_names:
                missing_columns.append("ALTER TABLE transactions ADD COLUMN deleted_at TIMESTAMP")
            if 'delete_reason' not in column_names:
                missing_columns.append("ALTER TABLE transactions ADD COLUMN delete_reason VARCHAR(255)")
            for ddl in missing_columns:
                db.session.execute(text(ddl))
                db.session.commit()
        seed_default_categories()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
