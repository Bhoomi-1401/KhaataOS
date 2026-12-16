from datetime import date, timedelta
import holidays

# shopkeeper's word -> library's name
NAMES = {"diwali": "Diwali", "holi": "Holi",
         "rakhi": "Raksha Bandhan", "dussehra": "Dussehra"}

def relative_date(word, today, kind):
    days = {"aaj": 0, "kl": 1, "kal": 1, "parso": 2, "parson": 2}
    if word not in days:
        return None
    n = days[word]
    if kind == "due":
        return today + timedelta(days=n)
    return today - timedelta(days=n)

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

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]

def named_date(word, today, kind):
    parts = word.split()
    if len(parts) != 2 or not parts[0].isdigit() or parts[1][:3] not in MONTHS:
        return None
    month = MONTHS.index(parts[1][:3]) + 1
    step = 1 if kind == "due" else -1
    for year in (today.year, today.year + step):
        try:
            d = date(year, month, int(parts[0]))
        except ValueError:   # e.g. 30 feb
            continue
        if (kind == "due" and d >= today) or (kind != "due" and d <= today):
            return d
    return None

import re

NUMBER_WORDS = {"ek": 1, "do": 2, "teen": 3, "char": 4,
                "paanch": 5, "saat": 7, "das": 10}

COUNTED = re.compile(
    r"^(\d+|ek|do|teen|char|paanch|saat|das)\s+(din|hafte|hafta)\s+(baad|bad|mein|me|pehle)$"
)

def counted_date(word, today, kind):
    m = COUNTED.match(word)
    if not m:
        return None
    number, unit, direction = m.groups()
    n = int(number) if number.isdigit() else NUMBER_WORDS[number]
    if unit != "din":              # hafte / hafta = weeks
        n *= 7
    if direction == "pehle":       # "3 din pehle" = in the past
        return today - timedelta(days=n)
    if kind == "due":              # "5 din baad" only makes sense for a due date
        return today + timedelta(days=n)
    return None

def get_date(word, today, kind):
    word = word.lower().strip()
    if word in NAMES:
        dates = festival_list(NAMES[word], today.year)
        return festival_date(dates, today, kind)
    return (relative_date(word, today, kind)
            or counted_date(word, today, kind)
            or named_date(word, today, kind))

if __name__ == "__main__":
    today = date(2026, 12, 14)
    print(get_date("5 din baad", today, "due"))        # ?
    print(get_date("2 hafte baad", today, "due"))      # ?
    print(get_date("do din mein", today, "due"))       # ?
    print(get_date("3 din pehle", today, "taken_on"))  # ?