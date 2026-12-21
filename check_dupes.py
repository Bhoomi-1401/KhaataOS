from ledger import get_connection

conn = get_connection()
rows = conn.execute(
    """SELECT c.customer_id, '[' || c.name || ']', COUNT(d.debt_id)
       FROM customers c
       LEFT JOIN debts d ON d.customer_id = c.customer_id
       GROUP BY c.customer_id
       ORDER BY lower(c.name)"""
).fetchall()
for r in rows:
    print(r)
conn.close()