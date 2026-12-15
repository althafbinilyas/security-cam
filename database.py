import sqlite3
from datetime import datetime


def init_db(path):
    conn = sqlite3.connect(path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            label TEXT NOT NULL,
            snapshot_path TEXT
        )"""
    )
    conn.commit()
    return conn


def log_unknown(conn, snapshot_path):
    conn.execute(
        "INSERT INTO detections (timestamp, label, snapshot_path) VALUES (?, ?, ?)",
        (datetime.now().isoformat(timespec="seconds"), "Unknown", str(snapshot_path)),
    )
    conn.commit()