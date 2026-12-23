import psycopg
from psycopg.types.numeric import FloatLoader
from config import get_secret

class QmarkCursor(psycopg.Cursor):
    def execute(self, query, params=None, **kwargs):
        if params is not None:
            query = query.replace("?", "%s")   # SQLite style -> Postgres style
        return super().execute(query, params, **kwargs)

def get_connection():
    url = get_secret("DATABASE_URL")
    conn = psycopg.connect(url, cursor_factory=QmarkCursor)
    conn.adapters.register_loader("numeric", FloatLoader)
    return conn