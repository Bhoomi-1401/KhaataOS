from ledger import get_connection

conn = get_connection()
for row in conn.execute("SELECT customer_id, name FROM customers"):
    print(row)
conn.close()