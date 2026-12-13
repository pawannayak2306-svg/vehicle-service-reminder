"""
Dashboard, Notifications, and Service History Blueprint.
Module 5: Service History and Integration (Member 5)
"""

from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_db
from routes.auth_routes import login_required
from routes.reminder_routes import classify_reminder

history_bp = Blueprint("history", __name__)


@history_bp.route("/dashboard")
@login_required
def dashboard():
    """Render summary cards, overdue/upcoming notifications, and quick overview."""
    db = get_db()
    user_id = session["user_id"]

    total_vehicles = db.execute(
        "SELECT COUNT(*) FROM vehicles WHERE user_id = ?", (user_id,)
    ).fetchone()[0]

    completed_count = db.execute(
        "SELECT COUNT(*) FROM services WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()[0]

    total_spend = db.execute(
        "SELECT COALESCE(SUM(service_cost), 0) FROM services WHERE user_id = ? AND status = 'completed'",
        (user_id,),
    ).fetchone()[0]

    upcoming_rows = db.execute(
        """
        SELECT s.*, v.vehicle_name, v.brand, v.model, v.registration_number, v.current_km
        FROM services s
        JOIN vehicles v ON s.vehicle_id = v.id
        WHERE s.user_id = ? AND s.status = 'upcoming'
        ORDER BY COALESCE(s.next_service_date, '9999-12-31') ASC
        """,
        (user_id,),
    ).fetchall()

    overdue_alerts = []
    upcoming_alerts = []
    all_upcoming = []

    for row in upcoming_rows:
        item = dict(row)
        item.update(classify_reminder(row))
        all_upcoming.append(item)
        if item["urgency"] == "overdue":
            overdue_alerts.append(item)
        elif item["urgency"] == "due_soon":
            upcoming_alerts.append(item)

    recent_history = db.execute(
        """
        SELECT s.*, v.vehicle_name, v.registration_number
        FROM services s
        JOIN vehicles v ON s.vehicle_id = v.id
        WHERE s.user_id = ? AND s.status = 'completed'
        ORDER BY s.service_date DESC, s.id DESC
        LIMIT 5
        """,
        (user_id,),
    ).fetchall()

    stats = {
        "total_vehicles": total_vehicles,
        "upcoming_count": len(all_upcoming),
        "completed_count": completed_count,
        "overdue_count": len(overdue_alerts),
        "total_spend": total_spend,
    }

    return render_template(
        "dashboard.html",
        stats=stats,
        overdue_alerts=overdue_alerts,
        upcoming_alerts=upcoming_alerts,
        all_upcoming=all_upcoming[:5],
        recent_history=recent_history,
    )


@history_bp.route("/history")
@login_required
def service_history():
    """Display completed service records with vehicle filter and total cost."""
    db = get_db()
    user_id = session["user_id"]
    selected_vehicle = request.args.get("vehicle_id", "").strip()

    vehicles = db.execute(
        "SELECT id, vehicle_name, registration_number FROM vehicles WHERE user_id = ? ORDER BY vehicle_name",
        (user_id,),
    ).fetchall()

    query = """
        SELECT s.*, v.vehicle_name, v.brand, v.model, v.registration_number
        FROM services s
        JOIN vehicles v ON s.vehicle_id = v.id
        WHERE s.user_id = ? AND s.status = 'completed'
    """
    params = [user_id]

    if selected_vehicle:
        query += " AND s.vehicle_id = ?"
        params.append(selected_vehicle)

    query += " ORDER BY s.service_date DESC, s.id DESC"
    records = db.execute(query, params).fetchall()

    total_cost = sum(r["service_cost"] for r in records)

    return render_template(
        "history.html",
        records=records,
        vehicles=vehicles,
        selected_vehicle=selected_vehicle,
        total_cost=total_cost,
        today=date.today().isoformat(),
    )


@history_bp.route("/history/add", methods=["POST"])
@login_required
def add_history_record():
    """Allow directly logging a past completed service record."""
    user_id = session["user_id"]
    vehicle_id = request.form.get("vehicle_id", "").strip()
    service_type = request.form.get("service_type", "").strip()
    service_date = request.form.get("service_date", "").strip()
    service_centre = request.form.get("service_centre", "").strip()
    service_cost_raw = request.form.get("service_cost", "0").strip() or "0"
    notes = request.form.get("notes", "").strip()

    if not all([vehicle_id, service_type, service_date, service_centre]):
        flash("Vehicle, service type, service date, and service centre are required.", "danger")
        return redirect(url_for("history.service_history"))

    try:
        service_cost = float(service_cost_raw)
        if service_cost < 0:
            raise ValueError
    except ValueError:
        flash("Service cost must be a valid non-negative number.", "danger")
        return redirect(url_for("history.service_history"))

    db = get_db()
    vehicle = db.execute(
        "SELECT id FROM vehicles WHERE id = ? AND user_id = ?",
        (vehicle_id, user_id),
    ).fetchone()
    if not vehicle:
        flash("Selected vehicle was not found.", "danger")
        return redirect(url_for("history.service_history"))

    db.execute(
        """
        INSERT INTO services
        (user_id, vehicle_id, service_type, reminder_mode, service_date, service_centre, service_cost, notes, status)
        VALUES (?, ?, ?, 'date', ?, ?, ?, ?, 'completed')
        """,
        (user_id, vehicle_id, service_type, service_date, service_centre, service_cost, notes),
    )
    db.commit()
    flash("Past service record added to history.", "success")
    return redirect(url_for("history.service_history"))


@history_bp.route("/history/delete/<int:service_id>", methods=["POST"])
@login_required
def delete_history_record(service_id):
    """Delete a completed service history entry."""
    db = get_db()
    cursor = db.execute(
        "DELETE FROM services WHERE id = ? AND user_id = ? AND status = 'completed'",
        (service_id, session["user_id"]),
    )
    db.commit()
    if cursor.rowcount == 0:
        flash("History record not found.", "warning")
    else:
        flash("Service history record deleted.", "info")
    return redirect(url_for("history.service_history"))
