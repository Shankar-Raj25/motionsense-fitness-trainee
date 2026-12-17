"""SQLite workout & yoga session history storage."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "motionsense_history.db"


@dataclass(frozen=True)
class HistoryRecord:
    """One saved workout or yoga session."""

    id: int
    timestamp: str
    mode: str
    activity_name: str
    result_text: str
    accuracy_pct: float
    calories_burned: float
    duration_seconds: float
    errors_summary: str


class HistoryStore:
    """Lightweight SQLite store for saving and querying past sessions."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    activity_name TEXT NOT NULL,
                    result_text TEXT NOT NULL,
                    accuracy_pct REAL NOT NULL,
                    calories_burned REAL NOT NULL,
                    duration_seconds REAL NOT NULL,
                    errors_summary TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_session(
        self,
        mode: str,
        activity_name: str,
        result_text: str,
        accuracy_pct: float,
        calories_burned: float,
        duration_seconds: float,
        errors_summary: str,
    ) -> None:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (
                    timestamp, mode, activity_name, result_text,
                    accuracy_pct, calories_burned, duration_seconds, errors_summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ts,
                    mode,
                    activity_name,
                    result_text,
                    float(accuracy_pct),
                    float(calories_burned),
                    float(duration_seconds),
                    errors_summary,
                ),
            )
            conn.commit()

    def list_sessions(self, limit: int = 50) -> List[HistoryRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, timestamp, mode, activity_name, result_text,
                       accuracy_pct, calories_burned, duration_seconds, errors_summary
                FROM sessions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [HistoryRecord(*r) for r in rows]

    def get_totals(self) -> Dict[str, float]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*), COALESCE(SUM(calories_burned), 0.0), COALESCE(AVG(accuracy_pct), 0.0)
                FROM sessions
                """
            ).fetchone()
        return {
            "total_sessions": int(row[0]),
            "total_calories": round(float(row[1]), 1),
            "avg_accuracy": round(float(row[2]), 1),
        }
