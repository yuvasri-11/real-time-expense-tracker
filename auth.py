"""JWT creation, validation, and Flask decorator for protected routes."""

from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Optional

import jwt
from flask import current_app, jsonify, request

from database import get_db


def _utc_now():
    return datetime.now(timezone.utc)


def create_access_token(user_id: int, expires_hours: int = 24) -> str:
    """Build a signed JWT with subject = user id."""
    secret = current_app.config["JWT_SECRET"]
    now = _utc_now()
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=expires_hours),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_token(token: str) -> Optional[dict]:
    """Validate JWT and return payload, or None if invalid."""
    try:
        return jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
        )
    except jwt.PyJWTError:
        return None


def get_bearer_token() -> Optional[str]:
    """Read Bearer token from Authorization header."""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    return auth[7:].strip() or None


def login_required(f):
    """Require valid JWT; attach current user row to flask.g as g.current_user."""

    @wraps(f)
    def decorated(*args, **kwargs):
        from flask import g

        token = get_bearer_token()
        if not token:
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        payload = decode_token(token)
        if not payload or "sub" not in payload:
            return jsonify({"error": "Invalid or expired token"}), 401

        try:
            user_id = int(payload["sub"])
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid token subject"}), 401

        row = get_db().execute(
            "SELECT id, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

        if row is None:
            return jsonify({"error": "User not found"}), 401

        g.current_user = dict(row)
        return f(*args, **kwargs)

    return decorated