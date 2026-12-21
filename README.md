
# CS-07 Part-Time Staff Payroll Computation System

## Project Description

The Part-Time Staff Payroll Computation System is a web-based application developed using Python and Flask. It helps manage employee information, attendance records, payroll computation, payslips, and payroll reports.

The system uses SQLite as its database for storing employee, attendance, and payroll information.

## Features

1. **Dashboard**
   - Displays the total number of employees.
   - Displays attendance records.
   - Displays payroll records.

2. **Employee Management**
   - Add new employees.
   - View employee information.
   - Edit employee information.
   - Delete employee records.

3. **Attendance Management**
   - Import attendance records using CSV files.
   - View employee attendance records.

4. **Payroll Computation**
   - Calculate regular pay.
   - Calculate overtime pay.
   - Compute gross pay.
   - Calculate payroll deductions.
   - Compute net pay.

5. **Payslip Management**
   - View individual employee payslips.
   - Print payslips.

6. **Payroll Reports**
   - View payroll records.
   - Export payroll data to CSV.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- CSV

## Project Structure

```text
Payroll_Python/
│
├── Screenshot
├── app.py
├── config.py
├── database.py
├── payroll.py
├── database.db
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── employees.html
│   ├── add_employee.html
│   ├── edit_employee.html
│   ├── attendance.html
│   ├── payroll.html
│   ├── reports.html
│   └── payslip.html
    └── architecture.html
│
├── uploads/
│
├── tests.py
└── README.md
```

## Installation and Setup

1. Install Python.
2. Open the project folder in Visual Studio Code.
3. Open the terminal.
4. Install the required packages:

```bash
pip install flask werkzeug
```

5. Run the application:

```bash
python app.py
```

6. Open your browser and visit:

```text
http://127.0.0.1:5055
```

## Attendance CSV Format

The attendance CSV file must contain the following columns:

```text
employee_id,work_date,regular_hours,overtime_hours
```

Example:

```csv
employee_id,work_date,regular_hours,overtime_hours
1,2026-12-01,8,2
1,2026-12-02,8,0
1,2026-12-03,8,1
```

## Project Purpose

This project demonstrates the application of Python programming, database management, web development, and payroll computation in managing part-time staff information and payroll records.

## Developer

**Student:** Jean Gamba
             Mariella Ovido
             Vladilyn Ranola
**Section:** IV-BSIT C  
**Subject:** ELEC 4
