from datetime import date
from ledger import get_connection

def pending_debts():
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.name, d.due_date,
               d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id
        WHERE d.due_date IS NOT NULL
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date
    """).fetchall()
    conn.close()
    return rows

def message(name, amount, due, today):
    days = (date.fromisoformat(due) - today).days
    start = f"Namaste {name} ji, aapke Rs {amount:g}"
    if days > 3:
        return None  # too early to remind
    if days > 1:
        return f"{start} ki last date {days} din mein aa rahi hai."
    if days == 1:
        return f"{start} ki last date kal hai. Please kal tak de dijiye."
    if days == 0:
        return f"{start} ki last date aaj hai."
    return f"{start} ki date ko {-days} din ho gaye hain. Please jaldi jama kar dijiye."

if __name__ == "__main__":
    today = date.today()
    for name, due, remaining in pending_debts():
        text = message(name, remaining, due, today)
        if text:
            print(text)