"""
Database initialization for Placement Prediction System
Creates SQLite tables: users, admin, predictions
"""
import sqlite3
import hashlib
import os


DB_PATH = os.path.join(os.path.dirname(__file__), 'placement.db')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Users table (students)
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')

    # Admin table
    c.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')

    # Predictions table
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            cgpa REAL NOT NULL,
            tenth_percentage REAL NOT NULL,
            twelfth_percentage REAL NOT NULL,
            communication_skills INTEGER NOT NULL,
            technical_skills INTEGER NOT NULL,
            internship_experience INTEGER NOT NULL,
            projects_count INTEGER NOT NULL,
            certifications INTEGER NOT NULL,
            aptitude_score REAL NOT NULL,
            placed INTEGER NOT NULL,
            probability REAL NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Seed default admin
    admin_password = hash_password("admin123")
    c.execute('''
        INSERT OR IGNORE INTO admin (username, password)
        VALUES (?, ?)
    ''', ("admin", admin_password))

    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")


if __name__ == "__main__":
    init_db()
