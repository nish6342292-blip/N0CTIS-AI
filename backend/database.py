import json
import sqlite3
from datetime import datetime, timezone
from typing import Any
from backend.config import DATABASE_PATH

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DATABASE_PATH), timeout=30)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            thread_id TEXT PRIMARY KEY,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            payload TEXT NOT NULL
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id TEXT NOT NULL,
            agent TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.commit()

def save_incident(thread_id: str, description: str, status: str, payload: dict[str, Any]):
    now = utc_now()
    with get_connection() as conn:
        conn.execute("""
        INSERT INTO incidents(thread_id, description, status, created_at, updated_at, payload)
        VALUES(?,?,?,?,?,?)
        ON CONFLICT(thread_id) DO UPDATE SET
          status=excluded.status, updated_at=excluded.updated_at, payload=excluded.payload
        """, (thread_id, description, status, now, now, json.dumps(payload, default=str)))
        conn.commit()

def get_incident(thread_id: str):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM incidents WHERE thread_id=?", (thread_id,)).fetchone()
    if not row:
        return None
    result = dict(row)
    result["payload"] = json.loads(result["payload"])
    return result

def list_incidents(limit: int = 50):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        result.append(item)
    return result

def add_event(thread_id: str, agent: str, message: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO events(thread_id, agent, message, created_at) VALUES(?,?,?,?)",
            (thread_id, agent, message, utc_now())
        )
        conn.commit()

def get_events(thread_id: str):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT agent, message, created_at FROM events WHERE thread_id=? ORDER BY id",
            (thread_id,)
        ).fetchall()
    return [dict(row) for row in rows]

def analytics():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
        resolved = conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE status='RESOLVED'"
        ).fetchone()[0]
        awaiting = conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE status='AWAITING_APPROVAL'"
        ).fetchone()[0]
    return {"total": total, "resolved": resolved, "awaiting_approval": awaiting}
