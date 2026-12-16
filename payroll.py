from config import OVERTIME_MULTIPLIER
COOP_SHARE = 250.00

# DEMONSTRATION RATES ONLY
DEDUCTION_RATES = {
    "SSS": 0.045,
    "PhilHealth": 0.025,
    "Pag-IBIG": 0.02,
    "Withholding Tax": 0.05
}


class Employee:
    def __init__(self, name, hourly_rate):
        self.name = name
        self.hourly_rate = float(hourly_rate)


class Payroll:
    def __init__(self, employee, regular_hours, overtime_hours):
        self.employee = employee
        self.regular_hours = float(regular_hours)
        self.overtime_hours = float(overtime_hours)

    def calculate(self):
        if self.regular_hours < 0 or self.overtime_hours < 0:
            raise ValueError("Working hours cannot be negative.")

        if self.employee.hourly_rate < 0:
            raise ValueError("Hourly rate cannot be negative.")

        regular_pay = (
            self.regular_hours * self.employee.hourly_rate
        )

        overtime_pay = (
            self.overtime_hours
            * self.employee.hourly_rate
            * OVERTIME_MULTIPLIER
        )

        gross_pay = regular_pay + overtime_pay

        sss = gross_pay * DEDUCTION_RATES["SSS"]
        philhealth = gross_pay * DEDUCTION_RATES["PhilHealth"]
        pagibig = gross_pay * DEDUCTION_RATES["Pag-IBIG"]
        tax = gross_pay * DEDUCTION_RATES["Withholding Tax"]

        coop_share = COOP_SHARE

        total_deductions = (
            sss + philhealth + pagibig + tax + coop_share
        )

        net_pay = gross_pay - total_deductions

        return {
            "regular_pay": round(regular_pay, 2),
            "overtime_pay": round(overtime_pay, 2),
            "gross_pay": round(gross_pay, 2),
            "sss": round(sss, 2),
            "philhealth": round(philhealth, 2),
            "pagibig": round(pagibig, 2),
            "withholding_tax": round(tax, 2),
            "coop_share": round(coop_share, 2),
            "total_deductions": round(total_deductions, 2),
            "net_pay": round(net_pay, 2)
        }