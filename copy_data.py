import sqlite3
from db import get_connection

old = sqlite3.connect("khaata.db")
old.row_factory = sqlite3.Row
TABLES = {"customers": "customer_id", "debts": "debt_id", "payments": "payment_id",
          "reminders_sent": None, "advances": "advance_id", "notes": "id"}

with get_connection() as pg:
    for table, key in TABLES.items():
        if pg.execute(f"SELECT count(*) FROM {table}").fetchone()[0]:
            print(table, "already has rows, skipped")
            continue
        rows = old.execute(f"SELECT * FROM {table}").fetchall()
        for row in rows:
            cols = ", ".join(row.keys())
            marks = ", ".join(["%s"] * len(row.keys()))
            pg.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(row))
        if key:  # make new IDs continue after the copied ones
            pg.execute(f"SELECT setval(pg_get_serial_sequence('{table}', '{key}'), "
                       f"COALESCE(MAX({key}), 0) + 1, false) FROM {table}")
        print(table, len(rows))