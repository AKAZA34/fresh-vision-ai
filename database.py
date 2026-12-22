"""SQLite database connection, schema initialization, migrations, and helpers."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

from flask import Flask, g
from werkzeug.security import generate_password_hash


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    produce_name TEXT NOT NULL DEFAULT 'General Produce',
    detected_food TEXT NOT NULL DEFAULT '',
    food_confidence REAL NOT NULL DEFAULT 0.0,
    food_category TEXT NOT NULL DEFAULT 'produce',
    source_type TEXT NOT NULL DEFAULT 'upload' CHECK (source_type IN ('upload', 'camera')),
    original_filename TEXT NOT NULL,
    stored_filename TEXT NOT NULL UNIQUE,
    image_width INTEGER,
    image_height INTEGER,
    file_size_bytes INTEGER,
    classification TEXT NOT NULL CHECK (classification IN ('Fresh', 'Moderate', 'Visibly Spoiled')),
    demo_confidence REAL NOT NULL,
    is_demo INTEGER NOT NULL DEFAULT 0 CHECK (is_demo IN (0, 1)),
    model_version TEXT NOT NULL,
    analysis_summary TEXT NOT NULL,
    metrics_json TEXT NOT NULL,
    class_probs_json TEXT NOT NULL DEFAULT '{}',
    observations_json TEXT NOT NULL DEFAULT '[]',
    recommendation TEXT NOT NULL,
    storage_tips_json TEXT NOT NULL,
    preservation_tips_json TEXT NOT NULL DEFAULT '[]',
    shelf_life_estimate TEXT NOT NULL DEFAULT '',
    quality_status TEXT NOT NULL DEFAULT 'Good',
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans (user_id);
CREATE INDEX IF NOT EXISTS idx_scans_classification ON scans (classification);
CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans (created_at DESC);
"""

# Safe additive migrations for databases created with earlier versions of FreshVision AI.
MIGRATION_COLUMNS: Dict[str, str] = {
    "detected_food": "TEXT NOT NULL DEFAULT ''",
    "food_confidence": "REAL NOT NULL DEFAULT 0.0",
    "food_category": "TEXT NOT NULL DEFAULT 'produce'",
    "source_type": "TEXT NOT NULL DEFAULT 'upload'",
    "class_probs_json": "TEXT NOT NULL DEFAULT '{}'",
    "observations_json": "TEXT NOT NULL DEFAULT '[]'",
    "preservation_tips_json": "TEXT NOT NULL DEFAULT '[]'",
    "shelf_life_estimate": "TEXT NOT NULL DEFAULT ''",
    "quality_status": "TEXT NOT NULL DEFAULT 'Legacy'",
}


def utc_now_iso() -> str:
    """Return the current UTC timestamp in a clean ISO-like format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def connect_db(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection configured with foreign keys and Row access."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_db(app: Flask) -> sqlite3.Connection:
    """Get a per-request SQLite connection stored on Flask's g object."""
    if "db" not in g:
        g.db = connect_db(Path(app.config["DATABASE_PATH"]))
    return g.db


def close_db(_error: Optional[BaseException] = None) -> None:
    """Close the SQLite connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _migrate_scans_table(conn: sqlite3.Connection) -> None:
    """Add any newly introduced columns to an existing scans table without data loss."""
    existing_cols = {
        row["name"] for row in conn.execute("PRAGMA table_info(scans)").fetchall()
    }
    for col_name, col_def in MIGRATION_COLUMNS.items():
        if col_name not in existing_cols:
            conn.execute(f"ALTER TABLE scans ADD COLUMN {col_name} {col_def}")


def init_db(app: Flask) -> None:
    """Create/migrate database tables and seed a default admin account if none exists."""
    db_path = Path(app.config["DATABASE_PATH"])
    conn = connect_db(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        _migrate_scans_table(conn)

        admin_email = app.config["ADMIN_EMAIL"].strip().lower()
        existing_admin = conn.execute(
            "SELECT id FROM users WHERE role = 'admin' LIMIT 1"
        ).fetchone()

        if existing_admin is None:
            existing_email = conn.execute(
                "SELECT id FROM users WHERE email = ?", (admin_email,)
            ).fetchone()
            if existing_email is None:
                conn.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash, role, is_active, created_at)
                    VALUES (?, ?, ?, 'admin', 1, ?)
                    """,
                    (
                        app.config["ADMIN_NAME"].strip() or "FreshVision Admin",
                        admin_email,
                        generate_password_hash(app.config["ADMIN_PASSWORD"]),
                        utc_now_iso(),
                    ),
                )
        conn.commit()
    finally:
        conn.close()
