import shutil
from ledger import get_connection

# (keep, duplicate) pairs. Remove any pair that is a different person.
PAIRS = [(8, 16), (9, 17), (18, 19)]

shutil.copy("khaata.db", "khaata_backup.db")   # backup before changing anything

conn = get_connection()
for keep, dup in PAIRS:
    for table in ("debts", "advances", "notes"):
        n = conn.execute(
            f"UPDATE {table} SET customer_id = ? WHERE customer_id = ?",
            (keep, dup),
        ).rowcount
        print(f"{table}: moved {n} rows from {dup} to {keep}")
    conn.execute("DELETE FROM customers WHERE customer_id = ?", (dup,))
conn.commit()
conn.close()