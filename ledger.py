from datetime import date
from db import get_connection

DB_FILE = "khaata.db"   # old SQLite file, no longer used here

def debt_status(customer_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT d.debt_id,
               d.total_amount,
               COALESCE(SUM(p.amount), 0) AS paid_on_time,
               CASE
                   WHEN d.due_date IS NULL THEN 'no due date'
                   WHEN COALESCE(SUM(p.amount), 0) >= d.total_amount THEN 'on time'
                   WHEN d.due_date < ? THEN 'late'
                   ELSE 'pending'
               END AS status
        FROM debts d
        LEFT JOIN payments p
               ON p.debt_id = d.debt_id
              AND (d.due_date IS NULL OR p.payment_date <= d.due_date)
        WHERE d.customer_id = ?
        GROUP BY d.debt_id
        """,
        (date.today().isoformat(), customer_id),
    )
    rows = cur.fetchall()
    conn.close()
    return rows