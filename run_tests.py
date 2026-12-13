import json
from extract import extract   # adjust to whatever your function is called

with open("tests.json", encoding="utf-8") as f:
    tests = json.load(f)

for t in tests:
    got = extract(t["text"])     # adjust key names to match your file
    expected = t["expected"]
    # TODO: compare got vs expected, print PASS/FAIL and which fields differ
    print(t["text"])
    print("  got:     ", got)
    print("  expected:", expected)