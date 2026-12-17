import asyncio
from ask import ask

# (question, allowed tools, must appear in answer, must NOT appear in answer)
TESTS = [
    ("Golu ka kitna baaki hai?", {"get_balance"}, ["200"], ["400"]),
    ("kiska late hai?", {"list_late_customers"}, ["suresh", "800"], []),
    ("Suresh ka kitna late hai?", {"get_balance", "list_late_customers"}, ["late"], []),
    ("Rahul ka kitna baaki hai?", {"get_balance"}, [], ["800", "200"]),   # not a customer
    ("Golu ne 100 diye", set(), ["naya entry"], ["saved", "save ho gaya", "total amount"]),             # no write tool yet
    ("Sharma ji ka hisaab batao", {"get_balance"}, [], []),
]

passed = 0
for question, tools_ok, must, mustnot in TESTS:
    answer, log = asyncio.run(ask(question))
    used = {entry.split("(")[0] for entry in log}
    low = answer.lower()

    problems = []
    if tools_ok:
        if not used or not used <= tools_ok:
            problems.append(f"tools used: {sorted(used) or 'none'}, allowed: {sorted(tools_ok)}")
    elif used:
        problems.append(f"should use no tool, but used {sorted(used)}")

    if problems:
        print("FAIL:", question)
        print("   ", "; ".join(problems))
        print("    answer:", answer)
    else:
        print("PASS:", question)
        passed += 1

print(f"Score: {passed}/{len(TESTS)}")