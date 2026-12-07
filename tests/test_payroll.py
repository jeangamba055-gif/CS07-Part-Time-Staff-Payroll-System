import pytest

from payroll import Employee, Payroll


def test_regular_pay():
    employee = Employee("Juan", 100)

    calculator = Payroll(employee, 40, 0)
    result = calculator.calculate()

    assert result["regular_pay"] == 4000
    assert result["overtime_pay"] == 0


def test_overtime_pay():
    employee = Employee("Juan", 100)

    calculator = Payroll(employee, 40, 5)
    result = calculator.calculate()

    assert result["overtime_pay"] == 625
    assert result["gross_pay"] == 4625


def test_net_pay():
    employee = Employee("Juan", 100)

    calculator = Payroll(employee, 40, 5)
    result = calculator.calculate()

    assert result["net_pay"] == 3977.50


def test_negative_hours():
    employee = Employee("Juan", 100)

    calculator = Payroll(employee, -5, 0)

    with pytest.raises(ValueError):
        calculator.calculate()