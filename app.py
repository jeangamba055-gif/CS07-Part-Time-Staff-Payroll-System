from flask import abort

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)

from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

import calendar
import csv
import os
import sqlite3
from werkzeug.utils import secure_filename

from config import SECRET_KEY
from database import get_db_connection, init_db
from payroll import Employee, Payroll
from datetime import date


app = Flask(__name__)
app.secret_key = SECRET_KEY

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# LOGIN PROTECTION
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


# ADMIN PROTECTION
def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view


# EMPLOYEE PROTECTION
def employee_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        if session.get("role") != "employee":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view


# DASHBOARD
@app.route("/")
@admin_required
def index():
    conn = get_db_connection()

    employees = conn.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    attendance = conn.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    payroll_count = conn.execute(
        "SELECT COUNT(*) FROM payroll"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        employees=employees,
        attendance=attendance,
        payroll_count=payroll_count
    )


# EMPLOYEE LIST
@app.route("/employees")
@admin_required
def employees():
    conn = get_db_connection()
    data = conn.execute(
        "SELECT * FROM employees ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("employees.html", employees=data)



# ADD EMPLOYEE
@app.route("/employees/add", methods=["GET", "POST"])
@admin_required
def add_employee():
    if request.method == "POST":
        name = request.form["name"].strip()
        position = request.form["position"].strip()
        email = request.form["email"].strip().lower()

        conn = get_db_connection()

        try:
            hourly_rate = float(request.form["hourly_rate"])

            if not name or not position or not email or hourly_rate <= 0:
                raise ValueError

            conn.execute(
                """
                INSERT INTO employees
                (name, position, email, hourly_rate)
                VALUES (?, ?, ?, ?)
                """,
                (name, position, email, hourly_rate)
            )

            conn.commit()
            flash("Employee added successfully!", "success")
            return redirect(url_for("employees"))

        except ValueError:
            flash("Please enter valid employee information.", "danger")

        except sqlite3.IntegrityError:
            flash("This email is already registered.", "danger")

        finally:
            conn.close()

    return render_template("add_employee.html")


# EDIT EMPLOYEE
@app.route("/employees/edit/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_employee(id):
    conn = get_db_connection()

    employee = conn.execute(
        "SELECT * FROM employees WHERE id = ?",
        (id,)
    ).fetchone()

    if not employee:
        conn.close()
        flash("Employee not found.", "danger")
        return redirect(url_for("employees"))

    if request.method == "POST":
        name = request.form["name"].strip()
        position = request.form["position"].strip()
        email = request.form["email"].strip().lower()

        try:
            hourly_rate = float(request.form["hourly_rate"])

            if not name or not position or not email or hourly_rate <= 0:
                raise ValueError

            conn.execute(
                """
                UPDATE employees
                SET name = ?, position = ?, email = ?, hourly_rate = ?
                WHERE id = ?
                """,
                (name, position, email, hourly_rate, id)
            )

            conn.commit()
            flash("Employee updated successfully!", "success")
            return redirect(url_for("employees"))

        except ValueError:
            flash("Please enter valid employee information.", "danger")

        except sqlite3.IntegrityError:
            flash("This email is already used by another employee.", "danger")

        finally:
            conn.close()

        return redirect(url_for("edit_employee", id=id))

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# DELETE EMPLOYEE
@app.route("/employees/delete/<int:id>", methods=["POST"])
@admin_required
def delete_employee(id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM attendance WHERE employee_id = ?", (id,)
    )

    conn.execute(
        "DELETE FROM payroll WHERE employee_id = ?", (id,)
    )

    # Delete employee login account first
    conn.execute(
        "DELETE FROM users WHERE employee_id = ?", (id,)
    )

    conn.execute(
        "DELETE FROM employees WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    flash("Employee deleted successfully!", "success")
    return redirect(url_for("employees"))


# ATTENDANCE RECORDS
@app.route("/attendance")
@admin_required
def attendance():
    conn = get_db_connection()

    records = conn.execute("""
        SELECT attendance.*, employees.name
        FROM attendance
        JOIN employees ON attendance.employee_id = employees.id
        ORDER BY work_date DESC
    """).fetchall()

    employees = conn.execute(
        "SELECT * FROM employees"
    ).fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        records=records,
        employees=employees
    )


# IMPORT ATTENDANCE CSV
@app.route("/attendance/import", methods=["POST"])
@admin_required
def import_attendance():
    file = request.files.get("file")

    if not file or not file.filename.lower().endswith(".csv"):
        flash("Please upload a CSV file.", "danger")
        return redirect(url_for("attendance"))

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    try:
        file.save(filepath)

        conn = get_db_connection()

        with open(filepath, newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)

            required = {
                "employee_id", "work_date",
                "regular_hours", "overtime_hours"
            }

            if not required.issubset(reader.fieldnames or []):
                raise ValueError("Invalid CSV columns.")

            for row in reader:
                employee_id = int(row["employee_id"])
                work_date = row["work_date"]
                regular_hours = float(row["regular_hours"])
                overtime_hours = float(row["overtime_hours"])

                employee = conn.execute(
                    "SELECT id FROM employees WHERE id = ?",
                    (employee_id,)
                ).fetchone()

                if not employee:
                    raise ValueError(
                        f"Employee ID {employee_id} does not exist."
                    )

                if regular_hours < 0 or overtime_hours < 0:
                    raise ValueError("Hours cannot be negative.")

                conn.execute("""
                    INSERT INTO attendance
                    (employee_id, work_date, regular_hours, overtime_hours)
                    VALUES (?, ?, ?, ?)
                """, (
                    employee_id,
                    work_date,
                    regular_hours,
                    overtime_hours
                ))

        conn.commit()
        conn.close()

        flash("Attendance imported successfully!", "success")

    except (ValueError, KeyError, OSError, csv.Error) as error:
        if "conn" in locals():
            conn.rollback()
            conn.close()

        flash(f"CSV import failed: {error}", "danger")

    return redirect(url_for("attendance"))


# HOLIDAY CALENDAR
@app.route("/holidays")
@admin_required
def holiday_calendar():
    today = date.today()

    year = request.args.get("year", today.year, type=int)
    month = request.args.get("month", today.month, type=int)

    if month < 1 or month > 12:
        month = today.month

    if year < 2000 or year > 2100:
        year = today.year

    conn = get_db_connection()

    records = conn.execute("""
        SELECT holiday_date, holiday_name, holiday_type
        FROM holidays
        WHERE strftime('%Y', holiday_date) = ?
        AND strftime('%m', holiday_date) = ?
    """, (str(year), f"{month:02d}")).fetchall()

    conn.close()

    holiday_map = {
        record["holiday_date"]: {
            "name": record["holiday_name"],
            "type": record["holiday_type"]
        }
        for record in records
    }

    weeks = calendar.monthcalendar(year, month)

    return render_template(
        "holidays.html",
        year=year,
        month=month,
        month_name=calendar.month_name[month],
        weeks=weeks,
        holiday_map=holiday_map
    )


# PAYROLL COMPUTATION
@app.route("/payroll", methods=["GET", "POST"])
@admin_required
def payroll_page():
    conn = get_db_connection()

    employees = conn.execute(
        "SELECT * FROM employees"
    ).fetchall()

    result = None

    if request.method == "POST":
        try:
            employee_id = int(request.form["employee_id"])

            start_date = date.fromisoformat(
                request.form["start_date"]
            )

            end_date = date.fromisoformat(
                request.form["end_date"]
            )

            if end_date < start_date:
                raise ValueError("End date cannot be earlier than start date.")

            employee_data = conn.execute(
                "SELECT * FROM employees WHERE id = ?",
                (employee_id,)
            ).fetchone()

            if not employee_data:
                raise ValueError("Employee not found.")

            hours = conn.execute("""
                SELECT
                    SUM(regular_hours) AS regular,
                    SUM(overtime_hours) AS overtime
                FROM attendance
                WHERE employee_id = ?
                AND work_date BETWEEN ? AND ?
            """, (
                employee_id,
                start_date.isoformat(),
                end_date.isoformat()
            )).fetchone()

            regular_hours = hours["regular"] or 0
            overtime_hours = hours["overtime"] or 0

            if regular_hours == 0 and overtime_hours == 0:
                raise ValueError("No attendance records for this period.")

            employee = Employee(
                employee_data["name"],
                employee_data["hourly_rate"]
            )

            calculator = Payroll(
                employee,
                regular_hours,
                overtime_hours
            )

            result = calculator.calculate()

            period = (
                f"{start_date.strftime('%B %d, %Y')} - "
                f"{end_date.strftime('%B %d, %Y')}"
            )

            result["employee_name"] = employee.name
            result["employee_id"] = employee_id
            result["period"] = period

            conn.execute("""
                INSERT INTO payroll (
                    employee_id, period, regular_pay,
                    overtime_pay, gross_pay, sss,
                    philhealth, pagibig, withholding_tax,
                    coop_share, total_deductions, net_pay
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                employee_id,
                period,
                result["regular_pay"],
                result["overtime_pay"],
                result["gross_pay"],
                result["sss"],
                result["philhealth"],
                result["pagibig"],
                result["withholding_tax"],
                result["coop_share"],
                result["total_deductions"],
                result["net_pay"]
            ))

            conn.commit()
            flash("Payroll computed successfully!", "success")

        except (ValueError, TypeError) as error:
            conn.rollback()
            flash(str(error), "danger")

        finally:
            conn.close()

        return redirect(url_for("reports"))

    conn.close()

    return render_template(
        "payroll.html",
        employees=employees,
        result=result
    )

# PAYROLL REGISTER
@app.route("/reports")
@admin_required
def reports():
    conn = get_db_connection()

    records = conn.execute("""
        SELECT payroll.*, employees.name
        FROM payroll
        JOIN employees ON payroll.employee_id = employees.id
        ORDER BY payroll.id DESC
    """).fetchall()

    conn.close()

    return render_template("reports.html", records=records)


#INDIVIDUAL PAYSLIP
@app.route("/payslip/<int:id>")
@login_required
def payslip(id):
    conn = get_db_connection()

    record = conn.execute("""
        SELECT payroll.*, employees.name, employees.position
        FROM payroll
        JOIN employees ON payroll.employee_id = employees.id
        WHERE payroll.id = ?
    """, (id,)).fetchone()

    conn.close()

    if not record:
        flash("Payslip not found.", "danger")

        if session.get("role") == "employee":
            return redirect(url_for("my_dashboard"))

        return redirect(url_for("reports"))

    if session.get("role") == "employee":
        if record["employee_id"] != session.get("employee_id"):
            abort(403)

    elif session.get("role") != "admin":
        abort(403)

    return render_template("payslip.html", record=record)

# EMPLOYEE REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        employee_id = request.form.get("employee_id", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not employee_id.isdigit() or int(employee_id) <= 0:
            flash("Please enter a valid Employee ID.", "danger")
            return render_template("register.html")

        if not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        conn = get_db_connection()

        try:
            employee = conn.execute(
                """
                SELECT * FROM employees
                WHERE id = ? AND LOWER(email) = ?
                """,
                (int(employee_id), email)
            ).fetchone()

            if not employee:
                flash(
                    "Employee ID and Company Email do not match.",
                    "danger"
                )
                return render_template("register.html")

            existing_user = conn.execute(
                """
                SELECT id FROM users
                WHERE employee_id = ? OR LOWER(email) = ?
                """,
                (int(employee_id), email)
            ).fetchone()

            if existing_user:
                flash("This employee is already registered.", "danger")
                return render_template("register.html")

            hashed_password = generate_password_hash(password)

            conn.execute(
                """
                INSERT INTO users
                (name, email, password, role, employee_id)
                VALUES (?, ?, ?, 'employee', ?)
                """,
                (
                    employee["name"],
                    email,
                    hashed_password,
                    int(employee_id)
                )
            )

            conn.commit()

            flash("Registration successful! You can now log in.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            conn.rollback()
            flash("This account is already registered.", "danger")

        finally:
            conn.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute(
            """
            SELECT * FROM users
            WHERE LOWER(email) = ?
            """,
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session["employee_id"] = user["employee_id"]

            flash("Login successful!", "success")

            if user["role"] == "admin":
                return redirect(url_for("index"))

            return redirect("/my-dashboard")

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# EMPLOYEE DASHBOARD
@app.route("/my-dashboard")
@employee_required
def my_dashboard():
    employee_id = session.get("employee_id")

    conn = get_db_connection()

    employee = conn.execute(
        """
        SELECT * FROM employees
        WHERE id = ?
        """,
        (employee_id,)
    ).fetchone()

    if not employee:
        conn.close()
        session.clear()
        flash("Employee account not found.", "danger")
        return redirect(url_for("login"))

    attendance = conn.execute(
        """
        SELECT * FROM attendance
        WHERE employee_id = ?
        ORDER BY work_date DESC
        """,
        (employee_id,)
    ).fetchall()

    payroll = conn.execute(
        """
        SELECT * FROM payroll
        WHERE employee_id = ?
        ORDER BY id DESC
        """,
        (employee_id,)
    ).fetchall()

    conn.close()

    return render_template(
        "my_dashboard.html",
        employee=employee,
        attendance=attendance,
        payroll=payroll
    )


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5055, debug=True)

  # SYSTEM ARCHITECTURE
@app.route("/system-architecture")
@login_required
def system_architecture():
    return render_template("architecture.html")


# INITIALIZE DATABASE
init_db()


# RUN APPLICATION
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5055, debug=True)