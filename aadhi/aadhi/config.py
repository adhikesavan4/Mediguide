"""Configuration settings for MediGuide AI."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Default Flask configuration for the educational prototype."""

    SECRET_KEY = os.environ.get("MEDIGUIDE_SECRET_KEY", "mediguide-ai-dev-secret-change-in-prod")
    DATABASE_PATH = os.environ.get("MEDIGUIDE_DB_PATH", str(BASE_DIR / "mediguide.db"))
    UPLOAD_FOLDER = str(BASE_DIR / "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit
    ALLOWED_LAB_EXTENSIONS = {"txt", "csv", "json", "pdf"}
    GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
