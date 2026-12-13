"""
Optional demo seed script to populate sample vehicles, reminders, and history
for college project demonstration.
Module 3: Database Management (Member 3)
"""

from datetime import date, timedelta
from werkzeug.security import generate_password_hash
from database.db import init_db
from config import Config
import sqlite3


def seed_demo_data():
    """Insert a demo user, sample vehicles, upcoming/overdue reminders, and history."""
    init_db()
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT id FROM users WHERE email = ?", ("demo@college.edu",)
    ).fetchone()
    if existing:
        print("Demo data already exists (demo@college.edu).")
        conn.close()
        return

    # 1. Create demo user
    password_hash = generate_password_hash("demo1234")
    cursor.execute(
        "INSERT INTO users (full_name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
        ("Aarav Sharma", "demo@college.edu", "9876543210", password_hash),
    )
    user_id = cursor.lastrowid

    # 2. Create demo vehicles
    vehicles = [
        ("Daily Commuter", "Honda", "City VX", "MH12AB1234", "Petrol", "2022-04-15", 24800),
        ("Family SUV", "Hyundai", "Creta SX", "MH12CD5678", "Diesel", "2021-08-20", 42500),
        ("Campus Bike", "Royal Enfield", "Classic 350", "MH12EF9012", "Petrol", "2023-01-10", 9800),
    ]
    vehicle_ids = []
    for v in vehicles:
        cursor.execute(
            """
            INSERT INTO vehicles
            (user_id, vehicle_name, brand, model, registration_number, fuel_type, purchase_date, current_km)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, *v),
        )
        vehicle_ids.append(cursor.lastrowid)

    today = date.today()
    overdue_date = (today - timedelta(days=5)).isoformat()
    due_soon_date = (today + timedelta(days=3)).isoformat()
    upcoming_date = (today + timedelta(days=20)).isoformat()
    past_date_1 = (today - timedelta(days=120)).isoformat()
    past_date_2 = (today - timedelta(days=60)).isoformat()

    # 3. Create upcoming, overdue, and completed service records
    services = [
        # Overdue by date
        (user_id, vehicle_ids[0], "Engine Oil & Filter Change", "date", overdue_date, None, None, "Honda Authorized Service", 0.0, "Synthetic 5W-30 oil due", "upcoming"),
        # Overdue by km (current_km 42500 >= due_km 42000)
        (user_id, vehicle_ids[1], "Brake Pad Inspection", "km", None, 42000, None, "Hyundai Care Center", 0.0, "Check front & rear pads", "upcoming"),
        # Upcoming soon (3 days)
        (user_id, vehicle_ids[2], "Chain Lube & General Check", "both", due_soon_date, 10000, None, "RE Service Studio", 0.0, "Routine 10k service", "upcoming"),
        # Upcoming later (20 days)
        (user_id, vehicle_ids[0], "Wheel Alignment & Balancing", "date", upcoming_date, None, None, "QuickFit Tyres", 0.0, "Before highway trip", "upcoming"),
        # Completed history records
        (user_id, vehicle_ids[0], "Periodic 20,000 km Service", "date", past_date_1, 20000, past_date_1, "Honda Authorized Service", 5450.00, "Oil, air filter, AC cabin filter replaced", "completed"),
        (user_id, vehicle_ids[1], "Battery & Coolant Service", "date", past_date_2, 38000, past_date_2, "Hyundai Care Center", 6200.00, "Coolant flush and battery terminals cleaned", "completed"),
    ]
    for s in services:
        cursor.execute(
            """
            INSERT INTO services
            (user_id, vehicle_id, service_type, reminder_mode, next_service_date, due_km,
             service_date, service_centre, service_cost, notes, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            s,
        )

    conn.commit()
    conn.close()
    print("Demo data seeded! Login with: demo@college.edu / demo1234")


if __name__ == "__main__":
    seed_demo_data()
