# Students will write this file in Step 1 — Database Setup
# This file should contain:
#   get_db()   — returns a SQLite connection with row_factory and foreign keys enabled
#   init_db()  — creates all tables using CREATE TABLE IF NOT EXISTS
#   seed_db()  — inserts sample data for development


"""SQLite data layer for Spendly."""
import sqlite3
from datetime import date
from pathlib import Path 

from werkzeug.security import generate_password_hash

DB_PATH = Path(__file__).resolve().parent.parent / "spendly.db"


def get_db():
    """Return a connection with named column access and foreign keys on."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they don't exist."""
    conn = get_db()
    try:
        with conn:  # commits on success, rolls back on error
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    name          TEXT NOT NULL,
                    email         TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT DEFAULT (datetime('now'))
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL,
                    amount      REAL NOT NULL,
                    category    TEXT NOT NULL,
                    date        TEXT NOT NULL,
                    description TEXT,
                    created_at  TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
    finally:
        conn.close()


def seed_db():
    """Insert a demo user and 8 expenses, only if there are no users."""
    conn = get_db()
    try:
        if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        today = date.today()
        # (day of month, amount, category, description)
        samples = [
            (1, 1200.00, "Bills", "Electricity bill"),
            (4, 250.00, "Food", "Lunch with friends"),
            (7, 80.00, "Transport", "Auto fare"),
            (10, 600.00, "Health", "Pharmacy"),
            (13, 450.00, "Entertainment", "Movie tickets"),
            (16, 1500.00, "Shopping", "New shoes"),
            (19, 200.00, "Other", "Gift wrap and card"),
            (22, 900.00, "Food", "Groceries"),
        ]

        with conn:
            user_id = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                ("Demo User", "demo@spendly.com",
                 generate_password_hash("demo123")),
            ).lastrowid

            conn.executemany(
                "INSERT INTO expenses "
                "(user_id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                [
                    # min() keeps early-month seeds from landing in the future
                    (user_id, amount, category,
                     today.replace(day=min(day, today.day)).isoformat(), note)
                    for day, amount, category, note in samples
                ],
            )
    finally:

        conn.close()

def get_user_by_email(email):
    """Return the user row for this email, or None."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
    finally:
        conn.close()


def create_user(name, email, password):
    """Insert a user and return the id. Duplicate emails raise IntegrityError."""
    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            ).lastrowid
    finally:
        conn.close()