from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
import csv
import os
from werkzeug.utils import secure_filename

from config import SECRET_KEY
from database import get_db_connection, init_db
from payroll import Employee, Payroll
from datetime import date

app = Flask(__name__)
app.secret_key = SECRET_KEY

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# DASHBOARD
@app.route("/")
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
def employees():
    conn = get_db_connection()
    data = conn.execute(
        "SELECT * FROM employees ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("employees.html", employees=data)


# ADD EMPLOYEE
@app.route("/employees/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form["name"].strip()
        position = request.form["position"].strip()

        try:
            hourly_rate = float(request.form["hourly_rate"])

            if not name or not position or hourly_rate <= 0:
                raise ValueError

            conn = get_db_connection()

            conn.execute(
                """
                INSERT INTO employees
                (name, position, hourly_rate)
                VALUES (?, ?, ?)
                """,
                (name, position, hourly_rate)
            )

            conn.commit()
            conn.close()

            flash("Employee added successfully!", "success")
            return redirect(url_for("employees"))

        except ValueError:
            flash("Please enter valid employee information.", "danger")

    return render_template("add_employee.html")


# EDIT EMPLOYEE
@app.route("/employees/edit/<int:id>", methods=["GET", "POST"])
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

        try:
            hourly_rate = float(request.form["hourly_rate"])

            if not name or not position or hourly_rate <= 0:
                raise ValueError

            conn.execute("""
                UPDATE employees
                SET name = ?, position = ?, hourly_rate = ?
                WHERE id = ?
            """, (name, position, hourly_rate, id))

            conn.commit()
            conn.close()

            flash("Employee updated successfully!", "success")
            return redirect(url_for("employees"))

        except ValueError:
            flash("Please enter valid employee information.", "danger")

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )



# DELETE EMPLOYEE
@app.route("/employees/delete/<int:id>", methods=["POST"])
def delete_employee(id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM attendance WHERE employee_id = ?", (id,)
    )

    conn.execute(
        "DELETE FROM payroll WHERE employee_id = ?", (id,)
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


# PAYROLL COMPUTATION
@app.route("/payroll", methods=["GET", "POST"])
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
                    total_deductions, net_pay
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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


# INDIVIDUAL PAYSLIP
@app.route("/payslip/<int:id>")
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
        return redirect(url_for("reports"))

    return render_template("payslip.html", record=record)


if __name__ == "__main__":
    init_db()
    app.run(
        host="127.0.0.1",
        port=5055,
        debug=True
    )