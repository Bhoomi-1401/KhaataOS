import notes
from db import get_connection

SHARMA, MEENA, EMPTY = -1, -2, -3     # negative ids: no real customer has these
passed, failed = 0, 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name)


def cleanup():
    with get_connection() as conn:
        conn.execute("DELETE FROM notes WHERE customer_id < 0")


cleanup()          # start from the same empty state every time
try:
    notes.add_note(SHARMA, "Sharma ji ko festival se pehle yaad dilana")
    notes.add_note(MEENA, "Meena ko Diwali pe yaad dilana")

    found = notes.find_notes(SHARMA, "Sharma ji ko kab yaad dilana hai?")
    check("relevant note is found", len(found) >= 1)

    check("no notes -> empty", notes.find_notes(EMPTY, "kya note hai?") == [])

    texts = [t for _, t in notes.find_notes(SHARMA, "Diwali pe yaad dilana")]
    check("customer filter works", all("Meena" not in t for t in texts))

    r = notes.add_note(SHARMA, "Sharma ji ko tyohar se pehle yaad dilana")
    check("duplicate is blocked", r["saved"] is False and r["reason"] == "duplicate")

    r = notes.add_note(SHARMA, "Sharma ji ka phone number badal gaya")
    check("different note is saved", r["saved"] is True)

    r = notes.add_note(SHARMA, "Sharma ji ko tyohar se pehle yaad dilana", force=True)
    check("force=True overrides", r["saved"] is True)

    r = notes.add_note(SHARMA, "   ")
    check("empty note refused", r["saved"] is False)
finally:
    cleanup()      # runs even if a test crashes

print(f"\n{passed} passed, {failed} failed")