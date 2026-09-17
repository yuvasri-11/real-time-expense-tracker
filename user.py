"""User persistence: signup lookup and fetch by id."""

import sqlite3


def create_user(db, email: str, password_hash: str) -> int:
    """Insert user; returns new user id. Raises sqlite3.IntegrityError on duplicate email."""
    cur = db.execute(
        "INSERT INTO users (email, password_hash) VALUES (?, ?)",
        (email.strip().lower(), password_hash),
    )
    db.commit()
    return cur.lastrowid


def get_user_by_email(db, email: str):
    """Return user row or None."""
    return db.execute(
        "SELECT id, email, password_hash, created_at FROM users WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()


def get_user_by_id(db, user_id: int):
    """Return user row (without password) or None."""
    return db.execute(
        "SELECT id, email, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
