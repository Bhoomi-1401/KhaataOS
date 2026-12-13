from datetime import date
import calendar

from datetime import date


def day_month_to_date(day, month, field, today):
    # Step 1: try the current year first
    try:
        candidate = date(today.year, month, day)
    except ValueError:          # e.g. 30 feb doesn't exist
        return None

    # Step 2: is it on the wrong side of today?
    if field == "due":
        if candidate < today:                       # due dates can't be in the past
            candidate = date(today.year + 1, month, day)
    elif field == "taken_on":
        if candidate > today:                       # loans can't be taken in the future
            candidate = date(today.year - 1, month, day)

    return candidate


if __name__ == "__main__":
    today = date(2026, 11, 15)
    print(day_month_to_date(28, 1,  "taken_on", today))
    print(day_month_to_date(28, 1,  "due",      today))
    print(day_month_to_date(28, 12, "taken_on", today))
    print(day_month_to_date(30, 2,  "due",      today))