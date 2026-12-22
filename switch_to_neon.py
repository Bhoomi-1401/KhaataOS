import re
from pathlib import Path

def edit(name, pairs):
    path = Path(name)
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        text, count = re.subn(old, new, text)
        print(name, "->", count, "changes for", old)
    path.write_text(text, encoding="utf-8")

IMPORT = (r"(?m)^import sqlite3.*$", "from db import get_connection")
CONNECT = (r"sqlite3\.connect\([^)]*\)", "get_connection()")
PRAGMA = (r'(?m)^.*PRAGMA foreign_keys.*\n', "")
P_ROWID = (r"\bp\.rowid\b", "p.payment_id")
ROWID = (r"\browid=\?", "payment_id=?")

edit("ledger.py", [IMPORT, CONNECT, PRAGMA])
edit("notes.py", [IMPORT, CONNECT])
edit("khaata_server.py", [IMPORT, CONNECT])
edit("trash.py", [P_ROWID, ROWID])
edit("app.py", [P_ROWID])