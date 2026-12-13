import sqlite3

conn = sqlite3.connect("khaata.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

def add_customer(name):
    cur.execute("INSERT INTO customers (name) VALUES (?)", (name,))
    return cur.lastrowid          # the ID SQLite just generated

def add_debt(customer_id, total, due):
    cur.execute(
        "INSERT INTO debts (customer_id, total_amount, due_date) VALUES (?, ?, ?)",
        (customer_id, total, due),
    )
    return cur.lastrowid

def add_payment(debt_id, amount, date):
    cur.execute(
        "INSERT INTO payments (debt_id, amount, payment_date) VALUES (?, ?, ?)",
        (debt_id, amount, date),
    )

# Sharma ji: pays on time, twice
sharma = add_customer("Sharma ji")
d = add_debt(sharma, 2000, "2026-10-10")
add_payment(d, 2000, "2026-10-09")
d = add_debt(sharma, 1500, "2026-11-05")
add_payment(d, 1500, "2026-11-05")

# Meena: pays in two parts, the second one late
meena = add_customer("Meena")
d = add_debt(meena, 4000, "2026-10-20")
add_payment(d, 2500, "2026-10-18")
add_payment(d, 1500, "2026-10-28")

# Two different people with the same name
suresh_a = add_customer("Suresh")   # the kirana shop owner
suresh_b = add_customer("Suresh")   # the tailor
add_debt(suresh_a, 800, "2026-11-15")           # nothing paid yet
d = add_debt(suresh_b, 1200, None)              # no due date
add_payment(d, 300, "2026-11-01")

conn.commit()
conn.close()