"""
Application configuration for the Vehicle Service Reminder System.
Used by Member 2 (Backend) and Member 3 (Database).
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DATABASE_PATH = os.path.join(BASE_DIR, "database", "vehicle_service.db")
