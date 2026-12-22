import json
import math
from db import get_connection

DB_PATH = "khaata.db"      # use the same path your other files use



from embedder import embed_query, embed_passage

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    return dot / (norm_a * norm_b)


DUPLICATE_SCORE = 0.97  # first guess, we will tune it with real scores


def _ensure_table(conn):
    pass  # the table is created once by setup_neon.py


def add_note(customer_id, text, force=False):
    text = text.strip()
    if not text:
        return {"saved": False, "reason": "empty"}

    vec = embed_passage(text)
    conn = get_connection()
    _ensure_table(conn)

    if not force:
        rows = conn.execute(
            "SELECT note_text, embedding FROM notes WHERE customer_id = ?",
            (customer_id,),
        ).fetchall()
        best_score, best_text = 0.0, None
        for old_text, emb_json in rows:
            score = cosine(vec, json.loads(emb_json))
            if score > best_score:
                best_score, best_text = score, old_text
        if best_score >= DUPLICATE_SCORE:
            conn.close()
            return {"saved": False, "reason": "duplicate",
                    "similar": best_text, "score": round(best_score, 3)}

    conn.execute(
        "INSERT INTO notes (customer_id, note_text, embedding) VALUES (?, ?, ?)",
        (customer_id, text, json.dumps(vec)),
    )
    conn.commit()
    conn.close()
    return {"saved": True}


def list_notes(customer_id):
    conn = get_connection()
    _ensure_table(conn)
    rows = conn.execute(
        "SELECT created_at, note_text FROM notes "
        "WHERE customer_id = ? ORDER BY id DESC",
        (customer_id,),
    ).fetchall()
    conn.close()
    return rows                                  # text -> 1024 numbers
 


def find_notes(customer_id, question, top_k=3, min_score=0.0):
    q = embed_query(question)
    conn = get_connection()
    rows = conn.execute(
        "SELECT note_text, embedding FROM notes WHERE customer_id = ?",
        (customer_id,),                                 # customer filter
    ).fetchall()
    conn.close()

    scored = []
    for text, emb_json in rows:
        score = cosine(q, json.loads(emb_json))         # JSON text -> list
        if score >= min_score:                          # threshold
            scored.append((round(score, 3), text))

    scored.sort(reverse=True)                           # best match first
    return scored[:top_k]