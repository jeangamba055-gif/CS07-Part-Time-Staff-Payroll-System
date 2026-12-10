
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("database/payroll.db")
conn.row_factory = sqlite3.Row

name = input("Admin Name: ").strip()
email = input("Admin Email: ").strip().lower()
password = getpass("Admin Password: ")
confirm_password = getpass("Confirm Password: ")

if not name or not email or not password:
    print("All fields are required.")
elif password != confirm_password:
    print("Passwords do not match.")
else:
    try:
        hashed_password = generate_password_hash(password)

        conn.execute("""
            INSERT INTO users (name, email, password, role, employee_id)
            VALUES (?, ?, ?, 'admin', NULL)
        """, (name, email, hashed_password))

        conn.commit()
        print("Admin account created successfully!")

    except sqlite3.IntegrityError:
        print("This email is already registered.")

conn.close()
