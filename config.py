import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
IS_VERCEL = os.getenv("VERCEL") == "1"


def _default_database_uri() -> str:
    env_url = os.getenv("DATABASE_URL", "").strip()
    if env_url:
        if env_url.startswith("mysql://"):
            return env_url.replace("mysql://", "mysql+pymysql://", 1)
        if env_url.startswith("sqlite:///") and not env_url.startswith("sqlite:////") and env_url != "sqlite:///:memory:":
            rel = env_url[len("sqlite:///"):]
            abs_path = (BASE_DIR / rel).resolve()
            abs_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{abs_path.as_posix()}"
        return env_url
    if IS_VERCEL:
        return "sqlite:////tmp/mediguide.db"
    instance_dir = BASE_DIR / "instance"
    instance_dir.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{(instance_dir / 'mediguide.db').as_posix()}"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-in-production-mediguide-ai")
    SQLALCHEMY_DATABASE_URI = _default_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = (
        {"pool_pre_ping": True, "pool_recycle": 280}
        if SQLALCHEMY_DATABASE_URI.startswith("mysql")
        else {}
    )

    # Security & Sessions
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # File Uploads (stored outside static/ so users cannot bypass auth)
    UPLOAD_FOLDER = "/tmp/mediguide_uploads" if IS_VERCEL else str(BASE_DIR / "instance" / "uploads")
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
    ALLOWED_REPORT_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

    # External Integrations (all optional with safe fallbacks)
    AI_API_PROVIDER = os.getenv("AI_API_PROVIDER", "none").strip().lower()
    AI_API_KEY = os.getenv("AI_API_KEY", "").strip()
    AI_MODEL = os.getenv("AI_MODEL", "").strip()

    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()
    GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "").strip()

    TESSERACT_CMD = os.getenv("TESSERACT_CMD", "").strip()

    STUN_SERVERS = [
        s.strip()
        for s in os.getenv("STUN_SERVERS", "stun:stun.l.google.com:19302").split(",")
        if s.strip()
    ]
    TURN_SERVER_URL = os.getenv("TURN_SERVER_URL", "").strip()
    TURN_USERNAME = os.getenv("TURN_USERNAME", "").strip()
    TURN_CREDENTIAL = os.getenv("TURN_CREDENTIAL", "").strip()

    # Sample Data Notice
    APP_NAME = "MediGuide AI"
    APP_TAGLINE = "Your Smart Healthcare Companion"
    DEMO_DATA_DISCLAIMER = (
        "All doctor and clinic records shown in this application are fictional "
        "sample records created for academic project purposes and are not real healthcare providers."
    )
    MEDICAL_DISCLAIMER = (
        "MediGuide AI provides educational health guidance only. Symptom matching "
        "and automated lab report analysis are NOT a medical diagnosis and do NOT "
        "replace professional medical advice, diagnosis, or treatment. Always "
        "consult a qualified healthcare provider."
    )


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    UPLOAD_FOLDER = str(BASE_DIR / "instance" / "test_uploads")
    SECRET_KEY = "test-secret-key-mediguide"
