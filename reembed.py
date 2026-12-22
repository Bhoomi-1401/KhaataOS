import json
from db import get_connection
from embedder import embed_passage

with get_connection() as conn:
    rows = conn.execute("SELECT id, note_text FROM notes").fetchall()
    for note_id, text in rows:
        conn.execute("UPDATE notes SET embedding = ? WHERE id = ?",
                     (json.dumps(embed_passage(text)), note_id))
print("re-embedded", len(rows))