"""
Main Flask Application Entry Point.
Module 2 (Backend Setup) & Module 5 (Final Integration)
"""

from flask import Flask
from config import Config
from database.db import close_db, init_db, get_db
from routes.auth_routes import auth_bp
from routes.vehicle_routes import vehicle_bp
from routes.reminder_routes import reminder_bp, classify_reminder
from routes.history_routes import history_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure database tables exist at startup
    init_db()

    # Close DB connection cleanly after each request
    app.teardown_appcontext(close_db)

    # Register all 5-member module blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(vehicle_bp)
    app.register_blueprint(reminder_bp)
    app.register_blueprint(history_bp)

    # Make notification count available to navbar on every authenticated page
    @app.context_processor
    def inject_notifications():
        from flask import session
        if "user_id" not in session:
            return {"nav_alert_count": 0}
        db = get_db()
        rows = db.execute(
            """
            SELECT s.*, v.current_km
            FROM services s
            JOIN vehicles v ON s.vehicle_id = v.id
            WHERE s.user_id = ? AND s.status = 'upcoming'
            """,
            (session["user_id"],),
        ).fetchall()
        alert_count = sum(
            1 for r in rows if classify_reminder(r)["urgency"] in ("overdue", "due_soon")
        )
        return {"nav_alert_count": alert_count}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
