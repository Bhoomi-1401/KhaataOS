import tomllib
from pathlib import Path
import psycopg
from psycopg.types.numeric import FloatLoader

SECRETS = Path(__file__).parent / ".streamlit" / "secrets.toml"

class QmarkCursor(psycopg.Cursor):
    def execute(self, query, params=None, **kwargs):
        if params is not None:
            query = query.replace("?", "%s")   # SQLite style -> Postgres style
        return super().execute(query, params, **kwargs)

def get_connection():
    with open(SECRETS, "rb") as f:
        url = tomllib.load(f)["DATABASE_URL"]
    conn = psycopg.connect(url, cursor_factory=QmarkCursor)
    conn.adapters.register_loader("numeric", FloatLoader)
    return conn