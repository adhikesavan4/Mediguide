"""Authentication, password hashing, and CSRF protection utilities."""

import secrets
from functools import wraps
from typing import Any, Callable, Optional

from flask import abort, flash, g, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password: str) -> str:
    """Hash a plaintext password using Werkzeug PBKDF2/scrypt."""
    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verify a plaintext password against a stored hash."""
    return check_password_hash(password_hash, password)


def generate_csrf_token() -> str:
    """Get or create a per-session CSRF token."""
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf() -> None:
    """Validate CSRF token on state-changing POST requests."""
    if request.method == "POST":
        session_token = session.get("_csrf_token")
        form_token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
        if not session_token or not form_token or not secrets.compare_digest(session_token, form_token):
            abort(400, description="Invalid or missing CSRF token. Please refresh the page and try again.")


def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
    """Require an authenticated user in session."""

    @wraps(view)
    def wrapped_view(*args: Any, **kwargs: Any) -> Any:
        if getattr(g, "user", None) is None:
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view


def is_valid_email(email: str) -> bool:
    """Perform basic email format validation."""
    email = email.strip()
    if "@" not in email or "." not in email.split("@")[-1]:
        return False
    local, domain = email.split("@", 1)
    return bool(local) and bool(domain) and " " not in email


def get_logged_in_user_id() -> Optional[int]:
    """Return user ID from session if present."""
    uid = session.get("user_id")
    return int(uid) if uid is not None else None
