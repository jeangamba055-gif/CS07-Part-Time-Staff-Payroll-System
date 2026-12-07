import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE = os.path.join(BASE_DIR, "database", "payroll.db")

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "development-key-change-before-deployment"
)

OVERTIME_MULTIPLIER = 1.25

REGULAR_HOURS_PER_DAY = 8

DEDUCTION_RATES = {
    "SSS": 0.045,
    "PhilHealth": 0.025,
    "Pag-IBIG": 0.02,
    "Withholding Tax": 0.05
}