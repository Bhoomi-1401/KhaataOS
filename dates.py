from datetime import date, timedelta
import holidays

# shopkeeper's word -> library's name
NAMES = {"diwali": "Diwali", "holi": "Holi",
         "rakhi": "Raksha Bandhan", "dussehra": "Dussehra"}

def relative_date(word, today, kind):
    if word == "aaj":
        return today
    if word == "kl":
        if kind == "due":
            return today + timedelta(days=1)
        return today - timedelta(days=1)
    return None

def festival_list(name, year):
    india = holidays.India(years=range(year - 1, year + 3),
                           categories=("public", "optional"))
    return sorted(day for day, label in india.items()
                  if name in label.split("; "))

def festival_date(dates, today, kind):
    if kind == "due":
        for d in dates:
            if d >= today:
                return d
    else:
        for d in reversed(dates):
            if d <= today:
                return d
    return None

def get_date(word, today, kind):
    word = word.lower().strip()
    if word in NAMES:
        dates = festival_list(NAMES[word], today.year)
        return festival_date(dates, today, kind)
    return relative_date(word, today, kind)

if __name__ == "__main__":
    today = date(2026, 12, 14)
    print(get_date("kl", today, "taken_on"))
    print(get_date("kl", today, "due"))
    print(get_date("diwali", today, "due"))
    print(get_date("holi", today, "due"))