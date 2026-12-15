from ledger import get_connection

conn = get_connection()
for row in conn.execute("""
    SELECT c.name, d.total_amount, d.due_date,
           d.total_amount - COALESCE(SUM(p.amount), 0) AS remaining
    FROM debts d
    JOIN customers c ON c.customer_id = d.customer_id
    LEFT JOIN payments p ON p.debt_id = d.debt_id
    WHERE c.name = 'Golu'
    GROUP BY d.debt_id
"""):
    print(row)
conn.close()