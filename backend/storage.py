"""Small SQLite persistence layer for local conversations."""
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("LUMEN_DB_PATH", "data/lumen.sqlite3"))

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            role TEXT NOT NULL CHECK(role IN ('user','assistant','system')),
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("PRAGMA foreign_keys=ON")

def create_conversation(title: str) -> int:
    with connect() as db:
        cur = db.execute("INSERT INTO conversations(title) VALUES (?)", (title[:120] or "New chat",))
        return int(cur.lastrowid)

def add_message(conversation_id: int, role: str, content: str):
    with connect() as db:
        exists = db.execute("SELECT id FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        if not exists:
            raise LookupError("Conversation not found")
        db.execute("INSERT INTO messages(conversation_id,role,content) VALUES (?,?,?)", (conversation_id,role,content))
        db.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (conversation_id,))

def list_conversations():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM conversations ORDER BY updated_at DESC LIMIT 100")]

def get_conversation(conversation_id: int):
    with connect() as db:
        row = db.execute("SELECT * FROM conversations WHERE id=?", (conversation_id,)).fetchone()
        if not row:
            return None
        messages = [dict(m) for m in db.execute("SELECT * FROM messages WHERE conversation_id=? ORDER BY id", (conversation_id,))]
        return {"conversation":dict(row),"messages":messages}
