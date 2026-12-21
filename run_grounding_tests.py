from ask import is_grounded

passed, failed = 0, 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name)


notes = ["Sharma ji ko 15 Jan se pehle 2000 rupaye yaad dilana"]

# answer uses only numbers that are in the note
check("faithful answer passes",
      is_grounded("Sharma ji ko 15 Jan se pehle 2000 yaad dilana hai.", notes))

# answer invents an amount that is not in the note
check("invented amount is caught",
      not is_grounded("Sharma ji ko 5000 rupaye dene hain.", notes))

# answer invents a date
check("invented date is caught",
      not is_grounded("Sharma ji ko 20 Jan tak yaad dilana hai.", notes))

# answer with no numbers at all
check("no-number answer passes",
      is_grounded("Sharma ji ko yaad dilana hai.", notes))

# the known weakness: invented WORDS slip through
check("invented words are NOT caught (known gap)",
      is_grounded("Sharma ji ne kaha ki wo kal paise dega.", notes))

print(f"\n{passed} passed, {failed} failed")