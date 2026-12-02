"""SQLite storage for check-in sessions and reports (stdlib only).

Stores transcripts as text and reports as JSON. Audio is never stored. This is a demo
store for held-out OULAD students; a real deployment would need consent records,
retention limits and access control on top.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.checkin.session import CheckinState

SCHEMA = """
CREATE TABLE IF NOT EXISTS checkins (
    id          TEXT PRIMARY KEY,
    student_key TEXT NOT NULL,
    checkpoint  TEXT NOT NULL,
    status      TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL,
    state_json  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_checkins_student ON checkins(student_key, created_at);
CREATE TABLE IF NOT EXISTS reports (
    checkin_id  TEXT PRIMARY KEY REFERENCES checkins(id) ON DELETE CASCADE,
    created_at  TEXT NOT NULL,
    urgent      INTEGER NOT NULL,
    report_json TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class CheckinStore:
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON")
            if self.path != ":memory:":
                self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ---------------------------------------------------------------- sessions
    def save_state(self, state: CheckinState) -> None:
        payload = json.dumps(state.to_dict(), ensure_ascii=False)
        with self._lock:
            self._conn.execute(
                """INSERT INTO checkins (id, student_key, checkpoint, status, created_at, updated_at, state_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET status = excluded.status, updated_at = excluded.updated_at,
                                                 state_json = excluded.state_json""",
                (state.id, state.student_key, state.checkpoint, state.status, state.created_at, _now(), payload),
            )
            self._conn.commit()

    def get_state(self, checkin_id: str) -> CheckinState | None:
        with self._lock:
            row = self._conn.execute("SELECT state_json FROM checkins WHERE id = ?", (checkin_id,)).fetchone()
        return CheckinState.from_dict(json.loads(row["state_json"])) if row else None

    def list_checkins(self, student_key: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        sql = """SELECT c.id, c.student_key, c.checkpoint, c.status, c.created_at, c.updated_at,
                        r.urgent AS urgent, r.created_at AS report_at
                 FROM checkins c LEFT JOIN reports r ON r.checkin_id = c.id"""
        args: tuple[Any, ...] = ()
        if student_key:
            sql += " WHERE c.student_key = ?"
            args = (student_key,)
        sql += " ORDER BY c.created_at DESC LIMIT ?"
        with self._lock:
            rows = self._conn.execute(sql, (*args, int(limit))).fetchall()
        return [{**dict(r), "urgent": bool(r["urgent"]) if r["urgent"] is not None else None,
                 "has_report": r["report_at"] is not None} for r in rows]

    # ---------------------------------------------------------------- reports
    def save_report(self, checkin_id: str, report: dict[str, Any]) -> None:
        with self._lock:
            self._conn.execute(
                """INSERT INTO reports (checkin_id, created_at, urgent, report_json) VALUES (?, ?, ?, ?)
                   ON CONFLICT(checkin_id) DO UPDATE SET created_at = excluded.created_at,
                                                         urgent = excluded.urgent, report_json = excluded.report_json""",
                (checkin_id, _now(), int(bool(report.get("urgent"))), json.dumps(report, ensure_ascii=False)),
            )
            self._conn.commit()

    def get_report(self, checkin_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute("SELECT report_json FROM reports WHERE checkin_id = ?",
                                     (checkin_id,)).fetchone()
        return json.loads(row["report_json"]) if row else None
