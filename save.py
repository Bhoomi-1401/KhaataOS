from datetime import date
from ledger import get_connection
from extract import extract_and_resolve

def find_customer(conn, name):
    row = conn.execute(
        "SELECT customer_id FROM customers WHERE lower(name) = lower(?)", (name,)
    ).fetchone()
    return row[0] if row else None

def add_debt(conn, entry):
    customer_id = find_customer(conn, entry["person"])
    if customer_id is None:
        customer_id = conn.execute(
            "INSERT INTO customers (name) VALUES (?)", (entry["person"].title(),)
        ).lastrowid

    debt_id = conn.execute(
        "INSERT INTO debts (customer_id, total_amount, due_date) VALUES (?, ?, ?)",
        (customer_id, entry["amount"], entry["due"]),
    ).lastrowid

    left = entry["amount"]
    used = 0
    advances = conn.execute(
        "SELECT advance_id, amount FROM advances "
        "WHERE customer_id = ? AND kind = 'advance' AND amount > 0",
        (customer_id,),
    ).fetchall()
    for advance_id, amount in advances:
        part = min(left, amount)
        if part <= 0:
            break
        conn.execute(
            "INSERT INTO payments (debt_id, amount, payment_date) VALUES (?, ?, ?)",
            (debt_id, part, date.today().isoformat()))
        conn.execute("UPDATE advances SET amount = amount - ? WHERE advance_id = ?",
                     (part, advance_id))
        left -= part
        used += part

    if used:
        return f"Debt saved. Rs {used:g} advance adjusted."
    return "Debt saved."



def add_payment(conn, entry):
    customer_id = find_customer(conn, entry["person"])
    if customer_id is None:
        return "Customer not found, not saved."


    # unpaid debts, earliest due date first, no-due-date last
    debts = conn.execute(
        """
        SELECT d.debt_id, d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
        FROM debts d
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted = 0
        WHERE d.customer_id = ? AND d.deleted = 0
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date IS NULL, d.due_date, d.debt_id
        """,
        (customer_id,),
    ).fetchall()

    left = entry["amount"]
    paid_on = entry["taken_on"] or date.today().isoformat()

    # step 1: pay the debts
    for debt_id, remaining in debts:
        if left <= 0:
            break
        part = min(left, remaining)
        conn.execute(
            "INSERT INTO payments (debt_id, amount, payment_date) VALUES (?, ?, ?)",
            (debt_id, part, paid_on))
        left -= part

    # step 2: whatever is left is extra (outside the loop)
    if left > 0:
        kind = entry.get("extra_kind")
        if kind is None:
            return f"Rs {left:g} extra, NOT saved. Advance or bonus?"
        conn.execute(
            "INSERT INTO advances (customer_id, amount, kind, paid_on) VALUES (?, ?, ?, ?)",
            (customer_id, left, kind, paid_on))
        return f"Rs {left:g} saved as {kind}."
    return "Payment saved."

def save(text):
    conn = get_connection()
    for entry in extract_and_resolve(text)["entries"]:
        print(entry)
        if "UNCLEAR" in f"{entry.get('taken_on')} {entry.get('due')}":
            print("Date unclear, not saved.")
        elif input("Save this? (y/n): ").lower() == "y":
            action = add_payment if entry["type"] == "payment" else add_debt
            print(action(conn, entry))
            conn.commit()
    conn.close()

if __name__ == "__main__":
    save(input("Entry: "))