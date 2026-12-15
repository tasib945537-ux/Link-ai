"""Conversation persistence for SQLite (local) or PostgreSQL (hosted)."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
DB_PATH = Path(os.getenv("LUMEN_DB_PATH", "data/lumen.sqlite3"))


def _is_postgres() -> bool:
    return DATABASE_URL.startswith(("postgres://", "postgresql://"))


@contextmanager
def connect():
    """Yield a DB-API connection with dict-like rows for either supported database."""
    if _is_postgres():
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError("PostgreSQL configured but psycopg is not installed.") from exc
        with psycopg.connect(DATABASE_URL, row_factory=dict_row) as db:
            yield db
    else:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(DB_PATH) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            yield db


def _execute(db, sql: str, params=()):
    if _is_postgres():
        sql = sql.replace("?", "%s")
    return db.execute(sql, params)


def init_db():
    with connect() as db:
        if _is_postgres():
            _execute(db, """CREATE TABLE IF NOT EXISTS conversations (
                id BIGSERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            _execute(db, """CREATE TABLE IF NOT EXISTS messages (
                id BIGSERIAL PRIMARY KEY,
                conversation_id BIGINT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user','assistant','system')),
                content TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            _execute(db, "CREATE INDEX IF NOT EXISTS messages_conversation_id_idx ON messages(conversation_id, id)")
        else:
            _execute(db, """CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            _execute(db, """CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user','assistant','system')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")


def create_conversation(title: str) -> int:
    with connect() as db:
        if _is_postgres():
            row = _execute(db, "INSERT INTO conversations(title) VALUES (?) RETURNING id", (title[:120] or "New chat",)).fetchone()
            return int(row["id"])
        cur = _execute(db, "INSERT INTO conversations(title) VALUES (?)", (title[:120] or "New chat",))
        return int(cur.lastrowid)


def add_message(conversation_id: int, role: str, content: str):
    with connect() as db:
        exists = _execute(db, "SELECT id FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        if not exists:
            raise LookupError("Conversation not found")
        _execute(db, "INSERT INTO messages(conversation_id,role,content) VALUES (?,?,?)", (conversation_id, role, content))
        _execute(db, "UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (conversation_id,))


def list_conversations():
    with connect() as db:
        rows = _execute(db, "SELECT * FROM conversations ORDER BY updated_at DESC LIMIT 100").fetchall()
        return [dict(row) for row in rows]


def get_conversation(conversation_id: int):
    with connect() as db:
        row = _execute(db, "SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        if not row:
            return None
        messages = _execute(db, "SELECT * FROM messages WHERE conversation_id=? ORDER BY id", (conversation_id,)).fetchall()
        return {"conversation": dict(row), "messages": [dict(m) for m in messages]}


def export_backup() -> dict:
    """Return a portable JSON-safe snapshot of all conversations and messages."""
    with connect() as db:
        conversations = _execute(db, "SELECT id, title, created_at, updated_at FROM conversations ORDER BY id").fetchall()
        messages = _execute(db, "SELECT conversation_id, role, content, created_at FROM messages ORDER BY id").fetchall()
        return {
            "format": "lumen-ai-backup",
            "version": 1,
            "conversations": [dict(row) for row in conversations],
            "messages": [dict(row) for row in messages],
        }


def restore_backup(snapshot: dict) -> int:
    """Replace local chat data from a validated snapshot; caller validates its schema."""
    conversations = snapshot["conversations"]
    messages = snapshot["messages"]
    with connect() as db:
        _execute(db, "DELETE FROM messages")
        _execute(db, "DELETE FROM conversations")
        id_map = {}
        for item in conversations:
            if _is_postgres():
                row = _execute(
                    db,
                    "INSERT INTO conversations(title) VALUES (?) RETURNING id",
                    (item["title"][:120] or "New chat",),
                ).fetchone()
                new_id = int(row["id"])
            else:
                cur = _execute(db, "INSERT INTO conversations(title) VALUES (?)", (item["title"][:120] or "New chat",))
                new_id = int(cur.lastrowid)
            id_map[int(item["id"])] = new_id
        for item in messages:
            old_id = int(item["conversation_id"])
            if old_id in id_map:
                _execute(
                    db,
                    "INSERT INTO messages(conversation_id, role, content) VALUES (?,?,?)",
                    (id_map[old_id], item["role"], item["content"]),
                )
        return len(id_map)
