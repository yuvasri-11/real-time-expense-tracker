"""Password hashing using Werkzeug (bundled with Flask)."""

from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(plain: str) -> str:
    """Hash a plaintext password for storage."""
    return generate_password_hash(plain)


def verify_password(plain: str, password_hash: str) -> bool:
    """Return True if plaintext matches stored hash."""
    return check_password_hash(password_hash, plain)
