import os
import tempfile

import notes

# use a temporary database so tests never touch your real khaata.db
notes.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")

SHARMA, MEENA, EMPTY = 1, 2, 3     # fake customer ids
passed, failed = 0, 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name)


# --- setup: two customers with notes, one customer with none
notes.add_note(SHARMA, "Sharma ji ko festival se pehle yaad dilana")
notes.add_note(MEENA, "Meena ko Diwali pe yaad dilana")

# 1. a relevant note is found
found = notes.find_notes(SHARMA, "Sharma ji ko kab yaad dilana hai?")
check("relevant note is found", len(found) >= 1)

# 2. a customer with no notes returns nothing
check("no notes -> empty", notes.find_notes(EMPTY, "kya note hai?") == [])

# 3. customer filter: Sharma's search never returns Meena's note
texts = [t for _, t in notes.find_notes(SHARMA, "Diwali pe yaad dilana")]
check("customer filter works", all("Meena" not in t for t in texts))

# 4. unrelated question is rejected by the threshold
check("unrelated question -> empty",
      notes.find_notes(SHARMA, "cricket match ka score kya hai?") == [])

# 5. a reworded duplicate is blocked
r = notes.add_note(SHARMA, "Sharma ji ko tyohar se pehle yaad dilana")
check("duplicate is blocked", r["saved"] is False and r["reason"] == "duplicate")

# 6. a different note is saved
r = notes.add_note(SHARMA, "Sharma ji ka phone number badal gaya")
check("different note is saved", r["saved"] is True)

# 7. force=True saves a duplicate anyway
r = notes.add_note(SHARMA, "Sharma ji ko tyohar se pehle yaad dilana", force=True)
check("force=True overrides", r["saved"] is True)

# 8. empty note is refused
r = notes.add_note(SHARMA, "   ")
check("empty note refused", r["saved"] is False)

print(f"\n{passed} passed, {failed} failed")