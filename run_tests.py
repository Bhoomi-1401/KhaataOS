import json
from extract import extract

FIELDS = ["person", "amount", "type", "taken_on", "due"]

def clean(value):
    if isinstance(value, str):
        parts = value.lower().split()
        if len(parts) == 2 and parts[0].isdigit():
            parts[1] = parts[1][:3]      # january -> jan
        return " ".join(parts)
    return value

def compare(got, expected):
    if len(got) != len(expected):
        return [f"entries: got {len(got)}, expected {len(expected)}"]
    errors = []
    for g, e in zip(got, expected):
        for f in FIELDS:
            if clean(g.get(f)) != clean(e[f]):
                errors.append(f"{f}: got {g.get(f)}, expected {e[f]}")
    return errors

with open("tests.json", encoding="utf-8") as file:
    tests = json.load(file)

passed = 0
for t in tests:
    errors = compare(extract(t["text"])["entries"], t["expected"])
    if errors:
        print("FAIL:", t["text"])
        for error in errors:
            print("   ", error)
    else:
        passed += 1
        print("PASS:", t["text"])

print(f"Score: {passed}/{len(tests)}")