import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "study_planner.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = connect()
    with conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS subjects (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                name  TEXT NOT NULL UNIQUE,
                color TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                subject_id INTEGER REFERENCES subjects(id) ON DELETE CASCADE,
                due_date   TEXT NOT NULL,              -- YYYY-MM-DD
                priority   TEXT NOT NULL DEFAULT 'Medium',
                is_done    INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS study_sessions (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id       INTEGER REFERENCES subjects(id) ON DELETE SET NULL,
                started_at       TEXT NOT NULL,        -- YYYY-MM-DD HH:MM
                duration_seconds INTEGER NOT NULL
            );
            """
        )
    conn.close()


def query(sql, params=()):
    """Run a SELECT and return a list of rows (access columns by name)."""
    conn = connect()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def execute(sql, params=()):
    """Run an INSERT / UPDATE / DELETE and return the new row id."""
    conn = connect()
    try:
        with conn:
            return conn.execute(sql, params).lastrowid
    finally:
        conn.close()
