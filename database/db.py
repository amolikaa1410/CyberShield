
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "cybershield.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'admin'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_name TEXT NOT NULL,
            category TEXT,
            department TEXT,
            criticality TEXT,
            description TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risks (
            risk_id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER,
            threat TEXT,
            vulnerability TEXT,
            likelihood INTEGER,
            impact INTEGER,
            risk_score INTEGER,
            risk_level TEXT,
            status TEXT DEFAULT 'Open',
            FOREIGN KEY (asset_id) REFERENCES assets(asset_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            event_type TEXT,
            timestamp TEXT,
            severity TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS treatments (
            treatment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_id INTEGER,
            recommendation TEXT,
            status TEXT DEFAULT 'Pending',
            completion_date TEXT,
            FOREIGN KEY (risk_id) REFERENCES risks(risk_id)
        )
    """)

    conn.commit()
    conn.close()

import bcrypt


def create_default_admin():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM users WHERE username = ?",
        ("admin",)
    )

    if cursor.fetchone() is None:
        password = "Admin@123"
        hashed = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        cursor.execute(
            """INSERT INTO users
            (username, password_hash, role)
            VALUES (?, ?, ?)""",
            ("admin", hashed.decode("utf-8"), "admin")
        )

    conn.commit()
    conn.close()
