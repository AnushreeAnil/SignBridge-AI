import os
import sqlite3
import uuid
from datetime import datetime


DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "signbridge.db")


def get_connection(db_path=None):
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            predicted_label TEXT NOT NULL,
            confidence REAL NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id)
        )
        """
    )
    conn.commit()
    conn.close()


def create_session(db_path=None):
    session_id = f"session-{uuid.uuid4().hex[:8]}"
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sessions (session_id, created_at) VALUES (?, ?)",
        (session_id, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    return session_id


def log_prediction(db_path, session_id, predicted_label, confidence):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO predictions (session_id, predicted_label, confidence, created_at) VALUES (?, ?, ?, ?)",
        (session_id, predicted_label, confidence, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_recent_sessions(db_path=None, limit=8):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    rows = cursor.execute(
        """
        SELECT s.session_id, s.created_at, COUNT(p.id) AS prediction_count
        FROM sessions s
        LEFT JOIN predictions p ON p.session_id = s.session_id
        GROUP BY s.session_id
        ORDER BY s.created_at DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_dashboard_stats(db_path=None):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    stats = cursor.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM sessions) AS sessions,
            (SELECT COUNT(*) FROM predictions) AS total_predictions,
            (SELECT COUNT(DISTINCT predicted_label) FROM predictions) AS words_recognized,
            (SELECT AVG(confidence) FROM predictions) AS average_confidence
        """
    ).fetchone()
    conn.close()
    return {
        "sessions": stats["sessions"] or 0,
        "total_predictions": stats["total_predictions"] or 0,
        "words_recognized": stats["words_recognized"] or 0,
        "average_confidence": round(float(stats["average_confidence"] or 0.0), 2),
    }
