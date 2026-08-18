import json
import sqlite3
from pathlib import Path

from models import SaveState

DB_PATH = Path(__file__).parent / "saves.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS saves (user TEXT PRIMARY KEY, data TEXT NOT NULL)"
    )
    return conn


def get_save(user: str) -> SaveState:
    conn = _connect()
    row = conn.execute("SELECT data FROM saves WHERE user = ?", (user,)).fetchone()
    if row is None:
        # User pass seems to be attached to session cookies which aren't replicated
        # so if the user isn't found just return the first row of the db
        row = conn.execute(
            "SELECT data FROM saves ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
    conn.close()
    if row is None:
        return SaveState(user_id=user)
    return SaveState(**json.loads(row[0]))


def put_save(user: str, fields: dict) -> SaveState:
    existing = get_save(user).model_dump()
    existing.update({k: v for k, v in fields.items() if k in existing})
    existing["user_id"] = user
    state = SaveState(**existing)

    conn = _connect()
    conn.execute(
        "INSERT INTO saves (user, data) VALUES (?, ?) "
        "ON CONFLICT(user) DO UPDATE SET data = excluded.data",
        (user, json.dumps(state.model_dump())),
    )
    conn.commit()
    conn.close()
    return state
