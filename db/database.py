"""
DriveShare Database Module
Manages SQLite connection and schema initialization.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "driveshare.db")


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with row_factory set to Row."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Users ──────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL UNIQUE,
            email       TEXT    NOT NULL UNIQUE,
            password    TEXT    NOT NULL,          -- stored as SHA-256 hex
            balance     REAL    NOT NULL DEFAULT 500.0,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)

    # ── Security Questions (Chain-of-Responsibility pattern) ──────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS security_questions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL UNIQUE,
            question1   TEXT    NOT NULL,
            answer1     TEXT    NOT NULL,
            question2   TEXT    NOT NULL,
            answer2     TEXT    NOT NULL,
            question3   TEXT    NOT NULL,
            answer3     TEXT    NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Cars ───────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id        INTEGER NOT NULL,
            make            TEXT    NOT NULL,
            model           TEXT    NOT NULL,
            year            INTEGER NOT NULL,
            mileage         INTEGER NOT NULL,
            location        TEXT    NOT NULL,
            price_per_day   REAL    NOT NULL,
            description     TEXT,
            available       INTEGER NOT NULL DEFAULT 1,   -- 1=True, 0=False
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)

    # ── Bookings ───────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            car_id      INTEGER NOT NULL,
            renter_id   INTEGER NOT NULL,
            start_date  TEXT    NOT NULL,
            end_date    TEXT    NOT NULL,
            total_price REAL    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'pending',  -- pending/confirmed/cancelled
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (car_id)    REFERENCES cars(id),
            FOREIGN KEY (renter_id) REFERENCES users(id)
        )
    """)

    # ── Messages ───────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id   INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            content     TEXT    NOT NULL,
            is_read     INTEGER NOT NULL DEFAULT 0,
            sent_at     TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (sender_id)   REFERENCES users(id),
            FOREIGN KEY (receiver_id) REFERENCES users(id)
        )
    """)

    # ── Notifications ──────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            message     TEXT    NOT NULL,
            is_read     INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Watched Cars (Observer pattern) ───────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watched_cars (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            car_id          INTEGER NOT NULL,
            max_price       REAL,          -- notify if price drops to or below this
            UNIQUE(user_id, car_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (car_id)  REFERENCES cars(id)
        )
    """)

    # ── Reviews ────────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id  INTEGER NOT NULL UNIQUE,
            reviewer_id INTEGER NOT NULL,
            reviewee_id INTEGER NOT NULL,
            rating      INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            comment     TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (booking_id)  REFERENCES bookings(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id),
            FOREIGN KEY (reviewee_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized.")
