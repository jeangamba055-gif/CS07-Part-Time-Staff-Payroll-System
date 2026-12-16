
import pytest
from holiday_pay import calculate_holiday_pay


def test_regular_holiday_pay():
    result = calculate_holiday_pay(100, 8, "regular")

    assert result["regular_pay"] == 1600
    assert result["overtime_pay"] == 0
    assert result["total_pay"] == 1600


def test_special_holiday_pay():
    result = calculate_holiday_pay(100, 8, "special")

    assert result["regular_pay"] == 1040
    assert result["total_pay"] == 1040


def test_regular_holiday_with_overtime():
    result = calculate_holiday_pay(100, 8, "regular", 2)

    assert result["regular_pay"] == 1600
    assert result["overtime_pay"] == 520
    assert result["total_pay"] == 2120


def test_negative_hours():
    with pytest.raises(ValueError):
        calculate_holiday_pay(100, -1, "regular")


def test_invalid_holiday_type():
    with pytest.raises(ValueError):
        calculate_holiday_pay(100, 8, "invalid")
