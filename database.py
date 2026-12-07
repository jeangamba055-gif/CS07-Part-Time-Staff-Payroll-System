
import sqlite3
import os
from config import DATABASE


def get_db_connection():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            hourly_rate REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            work_date TEXT NOT NULL,
            regular_hours REAL NOT NULL,
            overtime_hours REAL DEFAULT 0,
            FOREIGN KEY(employee_id) REFERENCES employees(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS payroll (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            period TEXT NOT NULL,
            regular_pay REAL NOT NULL,
            overtime_pay REAL NOT NULL,
            gross_pay REAL NOT NULL,
            sss REAL NOT NULL,
            philhealth REAL NOT NULL,
            pagibig REAL NOT NULL,
            withholding_tax REAL NOT NULL,
            total_deductions REAL NOT NULL,
            net_pay REAL NOT NULL,
            FOREIGN KEY(employee_id) REFERENCES employees(id)
        )
    """)

    conn.commit()
    conn.close()
