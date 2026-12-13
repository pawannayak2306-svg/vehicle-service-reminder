"""
Service Reminder Blueprint (Schedules, Overdue/Upcoming Logic, Mark Completed).
Module 4: Vehicle Management and Reminders (Member 4)
"""

from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_db
from routes.auth_routes import login_required

reminder_bp = Blueprint("reminders", __name__, url_prefix="/reminders")


def classify_reminder(row):
    """
    Determine whether an upcoming reminder is 'overdue', 'due_soon', or 'scheduled',
    based on today's date and/or vehicle current_km.
    """
    today = date.today()
    reasons = []
    is_overdue = False
    is_due_soon = False

    next_date_str = row["next_service_date"]
    due_km = row["due_km"]
    current_km = row["current_km"] if "current_km" in row.keys() else 0

    if next_date_str:
        try:
            due_date = date.fromisoformat(next_date_str)
            delta_days = (due_date - today).days
            if delta_days < 0:
                is_overdue = True
                reasons.append(f"{abs(delta_days)} day(s) overdue")
            elif delta_days == 0:
                is_due_soon = True
                reasons.append("Due today")
            elif delta_days <= 7:
                is_due_soon = True
                reasons.append(f"Due in {delta_days} day(s)")
            else:
                reasons.append(f"Due in {delta_days} day(s)")
        except ValueError:
            pass

    if due_km is not None:
        km_left = due_km - current_km
        if km_left <= 0:
            is_overdue = True
            reasons.append(f"Odometer exceeded by {abs(km_left):,} km")
        elif km_left <= 500:
            is_due_soon = True
            reasons.append(f"{km_left:,} km remaining")
        else:
            reasons.append(f"{km_left:,} km remaining")

    if is_overdue:
        urgency = "overdue"
        label = "Overdue"
    elif is_due_soon:
        urgency = "due_soon"
        label = "Due Soon"
    else:
        urgency = "scheduled"
        label = "Upcoming"

    return {
        "urgency": urgency,
        "label": label,
        "reason": " | ".join(reasons) if reasons else "Scheduled",
    }


@reminder_bp.route("/")
@login_required
def list_reminders():
    """List all upcoming and overdue reminders for the current user."""
    db = get_db()
    user_id = session["user_id"]

    vehicles = db.execute(
        "SELECT id, vehicle_name, brand, model, registration_number, current_km FROM vehicles WHERE user_id = ? ORDER BY vehicle_name",
        (user_id,),
    ).fetchall()

    rows = db.execute(
        """
        SELECT s.*, v.vehicle_name, v.brand, v.model, v.registration_number, v.current_km
        FROM services s
        JOIN vehicles v ON s.vehicle_id = v.id
        WHERE s.user_id = ? AND s.status = 'upcoming'
        ORDER BY COALESCE(s.next_service_date, '9999-12-31') ASC, s.id DESC
        """,
        (user_id,),
    ).fetchall()

    reminders = []
    for row in rows:
        item = dict(row)
        item.update(classify_reminder(row))
        reminders.append(item)

    # Sort overdue first, then due_soon, then scheduled
    priority = {"overdue": 0, "due_soon": 1, "scheduled": 2}
    reminders.sort(key=lambda r: priority[r["urgency"]])

    return render_template(
        "reminders.html",
        reminders=reminders,
        vehicles=vehicles,
        today=date.today().isoformat(),
    )


@reminder_bp.route("/add", methods=["POST"])
@login_required
def add_reminder():
    """Create a new service reminder by date, km, or both."""
    user_id = session["user_id"]
    vehicle_id = request.form.get("vehicle_id", "").strip()
    service_type = request.form.get("service_type", "").strip()
    reminder_mode = request.form.get("reminder_mode", "date").strip()
    next_service_date = request.form.get("next_service_date", "").strip() or None
    due_km_raw = request.form.get("due_km", "").strip()
    service_centre = request.form.get("service_centre", "").strip()
    notes = request.form.get("notes", "").strip()

    if not vehicle_id or not service_type:
        flash("Please select a vehicle and enter a service type.", "danger")
        return redirect(url_for("reminders.list_reminders"))

    if reminder_mode not in ("date", "km", "both"):
        reminder_mode = "date"

    due_km = None
    if due_km_raw:
        try:
            due_km = int(due_km_raw)
            if due_km < 0:
                raise ValueError
        except ValueError:
            flash("Target kilometres must be a valid positive number.", "danger")
            return redirect(url_for("reminders.list_reminders"))

    if reminder_mode in ("date", "both") and not next_service_date:
        flash("Please select a next service date.", "danger")
        return redirect(url_for("reminders.list_reminders"))

    if reminder_mode in ("km", "both") and due_km is None:
        flash("Please enter target odometer kilometres.", "danger")
        return redirect(url_for("reminders.list_reminders"))

    if reminder_mode == "date":
        due_km = None
    elif reminder_mode == "km":
        next_service_date = None

    db = get_db()
    vehicle = db.execute(
        "SELECT id FROM vehicles WHERE id = ? AND user_id = ?",
        (vehicle_id, user_id),
    ).fetchone()
    if not vehicle:
        flash("Selected vehicle was not found.", "danger")
        return redirect(url_for("reminders.list_reminders"))

    db.execute(
        """
        INSERT INTO services
        (user_id, vehicle_id, service_type, reminder_mode, next_service_date, due_km,
         service_centre, notes, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'upcoming')
        """,
        (user_id, vehicle_id, service_type, reminder_mode, next_service_date, due_km, service_centre, notes),
    )
    db.commit()
    flash("Service reminder scheduled successfully.", "success")
    return redirect(url_for("reminders.list_reminders"))


@reminder_bp.route("/complete/<int:service_id>", methods=["POST"])
@login_required
def complete_reminder(service_id):
    """Mark an upcoming reminder as completed and move it to service history."""
    user_id = session["user_id"]
    service_date = request.form.get("service_date", "").strip() or date.today().isoformat()
    service_centre = request.form.get("service_centre", "").strip()
    service_cost_raw = request.form.get("service_cost", "0").strip() or "0"
    completed_km_raw = request.form.get("completed_km", "").strip()
    notes = request.form.get("notes", "").strip()

    try:
        service_cost = float(service_cost_raw)
        if service_cost < 0:
            raise ValueError
    except ValueError:
        flash("Service cost must be a valid non-negative amount.", "danger")
        return redirect(url_for("reminders.list_reminders"))

    completed_km = None
    if completed_km_raw:
        try:
            completed_km = int(completed_km_raw)
            if completed_km < 0:
                raise ValueError
        except ValueError:
            flash("Odometer reading must be a valid non-negative integer.", "danger")
            return redirect(url_for("reminders.list_reminders"))

    db = get_db()
    record = db.execute(
        "SELECT id, vehicle_id FROM services WHERE id = ? AND user_id = ? AND status = 'upcoming'",
        (service_id, user_id),
    ).fetchone()

    if not record:
        flash("Reminder not found or already completed.", "warning")
        return redirect(url_for("reminders.list_reminders"))

    db.execute(
        """
        UPDATE services
        SET status = 'completed',
            service_date = ?,
            service_centre = ?,
            service_cost = ?,
            notes = CASE WHEN ? != '' THEN ? ELSE notes END
        WHERE id = ? AND user_id = ?
        """,
        (service_date, service_centre, service_cost, notes, notes, service_id, user_id),
    )

    if completed_km is not None:
        db.execute(
            "UPDATE vehicles SET current_km = MAX(current_km, ?) WHERE id = ? AND user_id = ?",
            (completed_km, record["vehicle_id"], user_id),
        )

    db.commit()
    flash("Service marked as completed and moved to Service History!", "success")
    return redirect(url_for("reminders.list_reminders"))


@reminder_bp.route("/delete/<int:service_id>", methods=["POST"])
@login_required
def delete_reminder(service_id):
    """Delete an upcoming service reminder."""
    db = get_db()
    cursor = db.execute(
        "DELETE FROM services WHERE id = ? AND user_id = ? AND status = 'upcoming'",
        (service_id, session["user_id"]),
    )
    db.commit()
    if cursor.rowcount == 0:
        flash("Reminder not found.", "warning")
    else:
        flash("Service reminder deleted.", "info")
    return redirect(url_for("reminders.list_reminders"))
