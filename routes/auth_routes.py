"""
Authentication & User Profile Blueprint.
Module 2: Backend Development (Member 2)
"""

from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db

auth_bp = Blueprint("auth", __name__)


def login_required(view_func):
    """Decorator to protect routes that require a logged-in user."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)
    return wrapped_view


@auth_bp.route("/")
def index():
    """Public landing page; redirects logged-in users to dashboard."""
    if "user_id" in session:
        return redirect(url_for("history.dashboard"))
    return render_template("index.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user account with hashed password."""
    if "user_id" in session:
        return redirect(url_for("history.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password:
            flash("Full name, email, and password are required.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        db = get_db()
        existing_user = db.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()
        if existing_user:
            flash("An account with this email already exists.", "danger")
            return render_template("register.html")

        password_hash = generate_password_hash(password)
        db.execute(
            "INSERT INTO users (full_name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
            (full_name, email, phone, password_hash),
        )
        db.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate user credentials and start a session."""
    if "user_id" in session:
        return redirect(url_for("history.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["user_email"] = user["email"]

        flash(f"Welcome back, {user['full_name']}!", "success")
        return redirect(url_for("history.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    """Clear the user session and return to login page."""
    session.clear()
    flash("You have been logged out safely.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """View and update the logged-in user's profile and password."""
    db = get_db()
    user_id = session["user_id"]

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name:
            flash("Full name cannot be empty.", "danger")
            return redirect(url_for("auth.profile"))

        if new_password:
            if len(new_password) < 6:
                flash("New password must be at least 6 characters long.", "danger")
                return redirect(url_for("auth.profile"))
            if new_password != confirm_password:
                flash("New passwords do not match.", "danger")
                return redirect(url_for("auth.profile"))
            password_hash = generate_password_hash(new_password)
            db.execute(
                "UPDATE users SET full_name = ?, phone = ?, password_hash = ? WHERE id = ?",
                (full_name, phone, password_hash, user_id),
            )
        else:
            db.execute(
                "UPDATE users SET full_name = ?, phone = ? WHERE id = ?",
                (full_name, phone, user_id),
            )

        db.commit()
        session["user_name"] = full_name
        flash("Profile updated successfully.", "success")
        return redirect(url_for("auth.profile"))

    user = db.execute(
        "SELECT id, full_name, email, phone, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return render_template("profile.html", user=user)
