from ledger import get_connection

conn = get_connection()
names = ("Suresh", "Ramesh")
for name in names:
    ids = "SELECT customer_id FROM customers WHERE name = ?"
    conn.execute(f"DELETE FROM payments WHERE debt_id IN (SELECT debt_id FROM debts WHERE customer_id IN ({ids}))", (name,))
    conn.execute(f"DELETE FROM debts WHERE customer_id IN ({ids})", (name,))
    conn.execute("DELETE FROM customers WHERE name = ?", (name,))
conn.commit()
conn.close()