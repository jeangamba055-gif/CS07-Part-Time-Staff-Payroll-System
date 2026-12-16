
import sqlite3
import os
from config import DATABASE


def get_db_connection():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db_connection()

    # EMPLOYEES TABLE
    conn.execute("""
       CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        position TEXT NOT NULL,
        email TEXT,
        hourly_rate REAL NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
    """)

    # ADD EMAIL COLUMN TO EXISTING EMPLOYEE TABLE
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(employees)").fetchall()
    ]

    if "email" not in columns:
        conn.execute("ALTER TABLE employees ADD COLUMN email TEXT")

    # PREVENT DUPLICATE EMAILS
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_employees_email
        ON employees(email)
        WHERE email IS NOT NULL AND email != ''
    """)

    # ATTENDANCE TABLE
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

    # PAYROLL TABLE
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


    # ADD COOP SHARE COLUMN TO EXISTING PAYROLL TABLE
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(payroll)").fetchall()
    ]

    if "coop_share" not in columns:
        conn.execute("""
            ALTER TABLE payroll
            ADD COLUMN coop_share REAL NOT NULL DEFAULT 0
        """)


    # HOLIDAY CALENDAR TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS holidays (
            holiday_date TEXT PRIMARY KEY,
            holiday_name TEXT NOT NULL,
            holiday_type TEXT NOT NULL
        )
    """)


    # USERS TABLE
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'employee')),
            employee_id INTEGER UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(employee_id) REFERENCES employees(id)
        )
    """)

    conn.commit()
    conn.close()
