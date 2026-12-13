-- ============================================================
-- Vehicle Service Reminder System - SQLite Database Schema
-- Module 3: Database Management (Member 3)
-- ============================================================

PRAGMA foreign_keys = ON;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT DEFAULT '',
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- 2. Vehicles Table
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vehicle_name TEXT NOT NULL,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    registration_number TEXT NOT NULL,
    fuel_type TEXT NOT NULL,
    purchase_date TEXT NOT NULL,
    current_km INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    UNIQUE (user_id, registration_number)
);

-- 3. Services Table (Stores both Upcoming Reminders & Completed History)
CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    service_type TEXT NOT NULL,
    reminder_mode TEXT NOT NULL DEFAULT 'date',   -- 'date', 'km', or 'both'
    next_service_date TEXT,                       -- YYYY-MM-DD (nullable if km-only)
    due_km INTEGER,                               -- Target odometer km (nullable if date-only)
    service_date TEXT,                            -- Actual completion date YYYY-MM-DD
    service_centre TEXT DEFAULT '',
    service_cost REAL NOT NULL DEFAULT 0.0,
    notes TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'upcoming',      -- 'upcoming' or 'completed'
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles (id) ON DELETE CASCADE
);
