from datetime import datetime
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # Create Alerts Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            risk_level TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'Unresolved'
        )
    ''')
    
    # Create Predictions History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            slope_angle REAL,
            rainfall REAL,
            vibration REAL,
            rock_stability REAL,
            drone_score REAL,
            risk_level TEXT,
            probability REAL
        )
    ''')
    
    # Insert dummy user for testing if empty
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        # Simple plain text password for demo purposes (in real app, use hashing)
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'manager')")
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('engineer', 'engineer123', 'engineer')")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized.")
