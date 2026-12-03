"""Database helpers for VigilAI authentication."""

from __future__ import annotations

import sqlite3

import bcrypt

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    password BLOB NOT NULL,
    account_type TEXT NOT NULL,
    login_count INTEGER DEFAULT 0,
    total_time_spent REAL DEFAULT 0
)
"""


def hash_password(password: str) -> bytes:
    """Hash a non-empty password using bcrypt."""
    if not password:
        raise ValueError("password must not be empty")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())


def initialize_schema(connection: sqlite3.Connection) -> None:
    """Create the authentication schema without creating any user."""
    connection.execute(SCHEMA)
    connection.commit()


def create_initial_admin(connection: sqlite3.Connection, password: str) -> bool:
    """Create the first administrator with a user-supplied password.

    Returns ``True`` when a new admin is created and ``False`` when one already
    exists. The caller is responsible for obtaining the password securely from
    the UI and must never provide a hard-coded fallback.
    """
    hashed_password = hash_password(password)
    initialize_schema(connection)
    existing = connection.execute(
        "SELECT 1 FROM users WHERE name = ? LIMIT 1", ("admin",)
    ).fetchone()
    if existing:
        return False
    connection.execute(
        "INSERT INTO users (name, password, account_type) VALUES (?, ?, ?)",
        ("admin", hashed_password, "Administrator"),
    )
    connection.commit()
    return True


def verify_password(stored_hash: bytes, password: str) -> bool:
    """Verify a password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), stored_hash)
