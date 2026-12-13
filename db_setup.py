import sqlite3

conn = sqlite3.connect("khaata.db")
conn.execute("PRAGMA foreign_keys = ON")   # make SQLite enforce the links between tables
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS debts (
    debt_id      INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    total_amount REAL NOT NULL,
    due_date     TEXT             
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id   INTEGER PRIMARY KEY,
    debt_id      INTEGER NOT NULL REFERENCES debts(debt_id),
    amount       REAL NOT NULL,
    payment_date TEXT NOT NULL
);
""")

conn.commit()
conn.close()