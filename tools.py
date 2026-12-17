from datetime import date
from ledger import get_connection

def _timing(due):
    if due is None:
        return "no due date"
    days = (date.fromisoformat(due) - date.today()).days
    if days < 0:
        return f"{-days} din late"
    if days == 0:
        return "aaj due hai"
    return f"{days} din baad due hai"

def advance_balance(name):
    conn = get_connection()
    total = conn.execute("""
        SELECT COALESCE(SUM(a.amount), 0) FROM advances a
        JOIN customers c ON c.customer_id = a.customer_id
        WHERE lower(c.name) = lower(?) AND a.kind = 'advance'
    """, (name,)).fetchone()[0]
    conn.close()
    return total

def get_balance(name):
    conn = get_connection()
    customer = conn.execute(
        "SELECT customer_id FROM customers WHERE lower(name) = lower(?)", (name,)
    ).fetchone()
    if customer is None:
        conn.close()
        return {"error": f"No customer named {name}"}

    rows = conn.execute("""
        SELECT d.debt_id, d.total_amount, d.due_date,
               d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
        FROM debts d
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted = 0
        WHERE d.customer_id = ? AND d.deleted = 0
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date IS NULL, d.due_date
    """, (customer[0],)).fetchall()
    conn.close()

    return {
        "customer": name,
        "total_remaining": sum(r[3] for r in rows),
        "debts": [{"total": r[1], "due": r[2], "remaining": r[3],
                   "timing": _timing(r[2])} for r in rows],
    }


def late_customers():
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.name, d.due_date,
               d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted = 0
        WHERE d.deleted = 0 AND d.due_date IS NOT NULL AND d.due_date < ?
        GROUP BY d.debt_id
        HAVING remaining > 0
        ORDER BY d.due_date
    """, (date.today().isoformat(),)).fetchall()
    conn.close()
    return [{
        "customer": r[0],
        "due": r[1],
        "remaining": r[2],
        "days_late": (date.today() - date.fromisoformat(r[1])).days,
    } for r in rows]

def preview_payment(name: str, amount: float):
    """Look at what a payment would do. Saves nothing."""
    balance = get_balance(name)
    if "error" in balance:
        return balance

    owed = balance["total_remaining"]
    result = {"customer": name, "amount": amount, "saved": False}

    if owed > 0:
        result["case"] = "pay_debt"
        result["goes_to_debt"] = min(amount, owed)
        result["extra"] = max(amount - owed, 0)
        result["left_after"] = owed - result["goes_to_debt"]
        return result

    conn = get_connection()
    rows = conn.execute("""
        SELECT d.total_amount - COALESCE(SUM(p.amount), 0)
        FROM debts d
        JOIN customers c ON c.customer_id = d.customer_id
        LEFT JOIN payments p ON p.debt_id = d.debt_id AND p.deleted_on = d.deleted_on
        WHERE lower(c.name) = lower(?) AND d.deleted = 1
        GROUP BY d.debt_id
    """, (name,)).fetchall()
    conn.close()

    binned = sum(r[0] for r in rows if r[0] > 0)
    if binned > 0:
        result["case"] = "restore_first"
        result["binned_unpaid"] = binned
    else:
        result["case"] = "advance_or_bonus"
    return result

if __name__ == "__main__":
    print(get_balance("Golu"))
    print(get_balance("Nobody"))
    print(late_customers())