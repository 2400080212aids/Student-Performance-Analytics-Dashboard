"""
Database connection settings, read from environment variables so no
credentials live in the repository. See .env.example and the README.
"""
import os

DB_CONFIG = {
    "host": os.environ.get("DASH_DB_HOST", "localhost"),
    "user": os.environ.get("DASH_DB_USER", "dashboard_user"),
    "password": os.environ.get("DASH_DB_PASSWORD", ""),
    "database": os.environ.get("DASH_DB_NAME", "student_performance"),
}
