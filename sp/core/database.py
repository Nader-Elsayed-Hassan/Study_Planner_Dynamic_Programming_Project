"""SQLite storage. Pages call query() to read and execute() to write."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "study_planner.db"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # access columns by name: row["title"]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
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
                due_date   TEXT NOT NULL,                 -- YYYY-MM-DD
                priority   TEXT NOT NULL DEFAULT 'Medium',
                is_done    INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS study_sessions (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id       INTEGER REFERENCES subjects(id) ON DELETE SET NULL,
                started_at       TEXT NOT NULL,           -- YYYY-MM-DD HH:MM
                duration_seconds INTEGER NOT NULL
            );
            """
        )
    conn.close()


def query(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Run a SELECT and return all rows."""
    conn = connect()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def scalar(sql: str, params: tuple = ()):
    """Run a SELECT that returns one number (for example COUNT or SUM)."""
    return query(sql, params)[0][0]


def execute(sql: str, params: tuple = ()) -> int:
    """Run an INSERT / UPDATE / DELETE and return the new row id."""
    conn = connect()
    try:
        with conn:
            return conn.execute(sql, params).lastrowid
    finally:
        conn.close()
