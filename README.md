# Vehicle Service Reminder System (AutoCarePro)

A full-stack web application built with **HTML, CSS, JavaScript, Python Flask, and SQLite** to manage vehicles, schedule service reminders (by date or kilometres), track overdue alerts, and store complete service cost history.

## 5-Member Module Breakdown

- **Member 1 (Frontend UI & Styling):** `templates/base.html`, `templates/index.html`, `templates/login.html`, `templates/register.html`, `static/css/style.css`, `static/js/main.js`
- **Member 2 (Backend & Authentication):** `config.py`, `app.py`, `routes/auth_routes.py`, `templates/profile.html`
- **Member 3 (Database Management):** `database/schema.sql`, `database/db.py`, `database/seed_data.py`
- **Member 4 (Vehicle Management & Reminders):** `routes/vehicle_routes.py`, `routes/reminder_routes.py`, `templates/vehicles.html`, `templates/reminders.html`, `static/js/vehicles.js`, `static/js/reminders.js`
- **Member 5 (Service History & Integration):** `routes/history_routes.py`, `templates/dashboard.html`, `templates/history.html`, `app.py` integration

## How to Run Locally

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Optional: load sample vehicles, overdue/upcoming alerts, and history
python -m database.seed_data

# Start the Flask server
python app.py
```

Open `http://127.0.0.1:5000` in your browser.  
If you ran `seed_data`, you can log in with `demo@college.edu` / `demo1234` (or register a new account).
