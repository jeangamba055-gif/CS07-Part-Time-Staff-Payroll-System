
from database import get_db_connection

holidays = [
    # REGULAR HOLIDAYS
    ("2026-01-01", "New Year's Day", "regular"),
    ("2026-04-02", "Maundy Thursday", "regular"),
    ("2026-04-03", "Good Friday", "regular"),
    ("2026-04-09", "Araw ng Kagitingan", "regular"),
    ("2026-05-01", "Labor Day", "regular"),
    ("2026-06-12", "Independence Day", "regular"),
    ("2026-08-31", "National Heroes Day", "regular"),
    ("2026-11-30", "Bonifacio Day", "regular"),
    ("2026-12-25", "Christmas Day", "regular"),
    ("2026-12-30", "Rizal Day", "regular"),

    # SPECIAL NON-WORKING HOLIDAYS
    ("2026-02-17", "Chinese New Year", "special"),
    ("2026-04-04", "Black Saturday", "special"),
    ("2026-08-21", "Ninoy Aquino Day", "special"),
    ("2026-11-01", "All Saints' Day", "special"),
    ("2026-11-02", "All Souls' Day", "special"),
    ("2026-12-08", "Feast of the Immaculate Conception", "special"),
    ("2026-12-24", "Christmas Eve", "special"),
    ("2026-12-31", "Last Day of the Year", "special"),

    # SPECIAL WORKING DAY
    ("2026-02-25", "EDSA People Power Anniversary", "special_working"),
]

conn = get_db_connection()

conn.executemany("""
    INSERT OR IGNORE INTO holidays
    (holiday_date, holiday_name, holiday_type)
    VALUES (?, ?, ?)
""", holidays)

conn.commit()
conn.close()

print("2026 holidays successfully added!")
