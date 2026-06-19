"""
database/__init__.py
----------------------
Shared SQLite connection helper + schema setup for all three record types
in the app (blood panel, CBC panel, symptom checks). SQLite is used for the
same reasons as before: zero setup, real persistent SQL storage, easy to
read for a code review.
"""
import sqlite3
from config import Config


def get_connection():
    conn = sqlite3.connect(Config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            email         TEXT NOT NULL,
            glucose       REAL NOT NULL,
            hemoglobin    REAL NOT NULL,
            cholesterol   REAL NOT NULL,
            remarks       TEXT,
            risk_level    TEXT,
            created_at    TEXT NOT NULL,
            updated_at    TEXT NOT NULL
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cbc_records (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            email         TEXT NOT NULL,
            platelets     REAL NOT NULL,
            rbc           REAL NOT NULL,
            wbc           REAL NOT NULL,
            remarks       TEXT,
            risk_level    TEXT,
            created_at    TEXT NOT NULL,
            updated_at    TEXT NOT NULL
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS symptom_checks (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name         TEXT NOT NULL,
            date_of_birth     TEXT NOT NULL,
            email             TEXT NOT NULL,
            temperature       REAL NOT NULL,
            cough             INTEGER NOT NULL DEFAULT 0,
            sore_throat       INTEGER NOT NULL DEFAULT 0,
            runny_nose        INTEGER NOT NULL DEFAULT 0,
            body_ache         INTEGER NOT NULL DEFAULT 0,
            fatigue           INTEGER NOT NULL DEFAULT 0,
            headache          INTEGER NOT NULL DEFAULT 0,
            days_of_symptoms  INTEGER NOT NULL DEFAULT 0,
            remarks           TEXT,
            predicted_condition TEXT,
            created_at        TEXT NOT NULL,
            updated_at        TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()
