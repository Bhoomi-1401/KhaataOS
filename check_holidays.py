import holidays

india = holidays.India(years=[2027], categories=("public", "optional"))
for day, name in sorted(india.items()):
    print(day, name)