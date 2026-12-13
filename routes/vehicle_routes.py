"""
Vehicle Management Blueprint (Add, Edit, Delete, List).
Module 4: Vehicle Management and Reminders (Member 4)
"""

import sqlite3
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_db
from routes.auth_routes import login_required

vehicle_bp = Blueprint("vehicles", __name__, url_prefix="/vehicles")


def _parse_non_negative_int(raw_value, default=0):
    """Parse an integer >= 0 safely, returning None if invalid."""
    text = (raw_value or "").strip()
    if not text:
        return default
    try:
        value = int(text)
        return value if value >= 0 else None
    except ValueError:
        return None


@vehicle_bp.route("/")
@login_required
def list_vehicles():
    """Display all vehicles registered by the logged-in user."""
    db = get_db()
    vehicles = db.execute(
        """
        SELECT v.*,
               (SELECT COUNT(*) FROM services s
                WHERE s.vehicle_id = v.id AND s.status = 'upcoming') AS pending_reminders
        FROM vehicles v
        WHERE v.user_id = ?
        ORDER BY v.created_at DESC
        """,
        (session["user_id"],),
    ).fetchall()
    return render_template("vehicles.html", vehicles=vehicles)


@vehicle_bp.route("/add", methods=["POST"])
@login_required
def add_vehicle():
    """Add a new vehicle for the current user."""
    vehicle_name = request.form.get("vehicle_name", "").strip()
    brand = request.form.get("brand", "").strip()
    model = request.form.get("model", "").strip()
    registration_number = request.form.get("registration_number", "").strip().upper()
    fuel_type = request.form.get("fuel_type", "").strip()
    purchase_date = request.form.get("purchase_date", "").strip()
    current_km = _parse_non_negative_int(request.form.get("current_km"), default=0)

    if not all([vehicle_name, brand, model, registration_number, fuel_type, purchase_date]):
        flash("Please fill in all required vehicle fields.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    if current_km is None:
        flash("Current odometer (km) must be a valid non-negative number.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    db = get_db()
    try:
        db.execute(
            """
            INSERT INTO vehicles
            (user_id, vehicle_name, brand, model, registration_number, fuel_type, purchase_date, current_km)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                vehicle_name,
                brand,
                model,
                registration_number,
                fuel_type,
                purchase_date,
                current_km,
            ),
        )
        db.commit()
        flash(f"Vehicle '{vehicle_name}' added successfully.", "success")
    except sqlite3.IntegrityError:
        flash(f"A vehicle with registration '{registration_number}' already exists.", "danger")

    return redirect(url_for("vehicles.list_vehicles"))


@vehicle_bp.route("/edit/<int:vehicle_id>", methods=["POST"])
@login_required
def edit_vehicle(vehicle_id):
    """Update an existing vehicle owned by the current user."""
    vehicle_name = request.form.get("vehicle_name", "").strip()
    brand = request.form.get("brand", "").strip()
    model = request.form.get("model", "").strip()
    registration_number = request.form.get("registration_number", "").strip().upper()
    fuel_type = request.form.get("fuel_type", "").strip()
    purchase_date = request.form.get("purchase_date", "").strip()
    current_km = _parse_non_negative_int(request.form.get("current_km"), default=0)

    if not all([vehicle_name, brand, model, registration_number, fuel_type, purchase_date]):
        flash("All required vehicle fields must be filled.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    if current_km is None:
        flash("Current odometer (km) must be a valid non-negative number.", "danger")
        return redirect(url_for("vehicles.list_vehicles"))

    db = get_db()
    try:
        cursor = db.execute(
            """
            UPDATE vehicles
            SET vehicle_name = ?, brand = ?, model = ?, registration_number = ?,
                fuel_type = ?, purchase_date = ?, current_km = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                vehicle_name,
                brand,
                model,
                registration_number,
                fuel_type,
                purchase_date,
                current_km,
                vehicle_id,
                session["user_id"],
            ),
        )
        db.commit()
        if cursor.rowcount == 0:
            flash("Vehicle not found.", "warning")
        else:
            flash(f"Vehicle '{vehicle_name}' updated successfully.", "success")
    except sqlite3.IntegrityError:
        flash(f"Another vehicle already uses registration '{registration_number}'.", "danger")

    return redirect(url_for("vehicles.list_vehicles"))


@vehicle_bp.route("/delete/<int:vehicle_id>", methods=["POST"])
@login_required
def delete_vehicle(vehicle_id):
    """Delete a vehicle and its associated service records."""
    db = get_db()
    cursor = db.execute(
        "DELETE FROM vehicles WHERE id = ? AND user_id = ?",
        (vehicle_id, session["user_id"]),
    )
    db.commit()
    if cursor.rowcount == 0:
        flash("Vehicle not found.", "warning")
    else:
        flash("Vehicle and its service records were deleted.", "info")
    return redirect(url_for("vehicles.list_vehicles"))
