# database.py
import sqlite3
from datetime import datetime

def setup_database():
    """Creates the database and the requests_log table if they don't exist."""
    conn = sqlite3.connect('queries.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS requests_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            case_type TEXT NOT NULL,
            case_number TEXT NOT NULL,
            case_year TEXT NOT NULL,
            raw_response_html TEXT,
            status TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def log_request(case_type, case_number, case_year, html, status):
    """Logs a query and its outcome to the database."""
    conn = sqlite3.connect('queries.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO requests_log (timestamp, case_type, case_number, case_year, raw_response_html, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), case_type, case_number, case_year, html, status))
    conn.commit()
    conn.close()