
def calculate_holiday_pay(hourly_rate, hours_worked, holiday_type, overtime_hours=0):
    hourly_rate = float(hourly_rate)
    hours_worked = float(hours_worked)
    overtime_hours = float(overtime_hours)

    if hourly_rate < 0 or hours_worked < 0 or overtime_hours < 0:
        raise ValueError("Values cannot be negative.")

    if hours_worked > 8:
        raise ValueError("Regular hours cannot exceed 8.")

    rates = {
        "regular": {
            "regular": 2.00,
            "overtime": 2.60
        },
        "special": {
            "regular": 1.30,
            "overtime": 1.69
        }
    }

    if holiday_type not in rates:
        raise ValueError("Invalid holiday type.")

    regular_pay = hourly_rate * hours_worked * rates[holiday_type]["regular"]

    overtime_pay = (
        hourly_rate * overtime_hours * rates[holiday_type]["overtime"]
    )

    return {
        "regular_pay": round(regular_pay, 2),
        "overtime_pay": round(overtime_pay, 2),
        "total_pay": round(regular_pay + overtime_pay, 2)
    }
