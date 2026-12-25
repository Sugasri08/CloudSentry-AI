import json
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(os.getenv("SQLITE_PATH", "data/cloudsentry.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL, incident TEXT NOT NULL,
        diagnosis TEXT NOT NULL, severity TEXT, evidence TEXT)''')
    return conn

def save_incident(incident, diagnosis, severity="", evidence=None):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO incidents(created_at,incident,diagnosis,severity,evidence) VALUES(?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(), incident, diagnosis, severity,
             json.dumps(evidence or [])))

def search_history(keyword, limit=5):
    term = f"%{keyword}%"
    with _connect() as conn:
        rows = conn.execute(
            "SELECT created_at,incident,diagnosis,severity FROM incidents "
            "WHERE incident LIKE ? OR diagnosis LIKE ? ORDER BY id DESC LIMIT ?",
            (term, term, limit)).fetchall()
    return [{"created_at":r[0],"incident":r[1],"diagnosis":r[2],"severity":r[3]} for r in rows]

def recent_incidents(limit=20):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT created_at,incident,diagnosis,severity FROM incidents ORDER BY id DESC LIMIT ?",
            (limit,)).fetchall()
    return [{"created_at":r[0],"incident":r[1],"diagnosis":r[2],"severity":r[3]} for r in rows]
