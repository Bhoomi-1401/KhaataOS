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
    conn.execute(
        "INSERT INTO debts (customer_id, total_amount, due_date) VALUES (?, ?, ?)",
        (customer_id, entry["amount"], entry["due"]),
    )
    return "Debt saved."

def add_payment(conn, entry):
    customer_id = find_customer(conn, entry["person"])
    if customer_id is None:
        return "No such customer. Payment not saved."

    # unpaid debts, earliest due date first, no-due-date last
    debts = conn.execute(
        """
        SELECT d.debt_id, d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
        FROM debts d
        LEFT JOIN payments p ON p.debt_id = d.debt_id
        WHERE d.customer_id = ?
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date IS NULL, d.due_date, d.debt_id
        """,
        (customer_id,),
    ).fetchall()

    left = entry["amount"]
    paid_on = entry["taken_on"] or date.today().isoformat()
    for debt_id, remaining in debts:
        if left <= 0:
            break
        part = min(left, remaining)
        conn.execute(
            "INSERT INTO payments (debt_id, amount, payment_date) VALUES (?, ?, ?)",
            (debt_id, part, paid_on),
        )
        left -= part

    if left > 0:
        return f"Rs {left} extra, NOT saved. Advance or bonus? Please check."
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