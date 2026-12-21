from ledger import get_connection

conn = get_connection()
n = conn.execute(
    """DELETE FROM notes WHERE id NOT IN (
           SELECT MIN(id) FROM notes GROUP BY customer_id, note_text
       )"""
).rowcount
conn.commit()
conn.close()
print("removed duplicate notes:", n)