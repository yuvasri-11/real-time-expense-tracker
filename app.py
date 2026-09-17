"""
Real-Time Expense Tracking API (Flask + SQLite).

Run:  flask --app app run
Or:   python app.py

Set SECRET_KEY and JWT_SECRET in production.
"""

import os

from flask import Flask, jsonify

from database import close_db, init_db
from routes.auth import bp as auth_bp
from routes.budget import bp as budget_bp
from routes.dashboard import bp as dashboard_bp
from routes.expenses import bp as expenses_bp


def create_app() -> Flask:
    app = Flask(__name__)

    # Use env vars in production; defaults are for local development only.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    app.config["JWT_SECRET"] = os.environ.get("JWT_SECRET", app.config["SECRET_KEY"])

    # Ensure database file and tables exist before handling requests.
    init_db()

    app.teardown_appcontext(close_db)

    app.register_blueprint(auth_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(dashboard_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
