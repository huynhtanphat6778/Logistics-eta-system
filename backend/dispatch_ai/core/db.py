"""SQLite riêng cho phần mở rộng AI điều phối. Không đụng tới trips.db hay logistics_ext.db."""

from __future__ import annotations

import os
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

DEFAULT_DB = Path(__file__).resolve().parent / "data" / "dispatch_ai.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS delay_reports (
  report_id INTEGER PRIMARY KEY AUTOINCREMENT,
  trip_id TEXT NOT NULL,
  stop_order_id TEXT,
  vehicle_id TEXT,
  raw_message TEXT NOT NULL,
  reason TEXT NOT NULL,
  extra_minutes REAL,
  source TEXT NOT NULL CHECK (source IN ('ai', 'rule', 'manual')),
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS assistant_proposals (
  proposal_id INTEGER PRIMARY KEY AUTOINCREMENT,
  question TEXT NOT NULL,
  proposal_type TEXT NOT NULL,
  answer TEXT NOT NULL,
  payload_json TEXT,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'rejected')),
  created_at TEXT NOT NULL,
  resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS trash (
  trash_id INTEGER PRIMARY KEY AUTOINCREMENT,
  entity_type TEXT NOT NULL,
  entity_id INTEGER NOT NULL,
  payload_json TEXT NOT NULL,
  deleted_at TEXT NOT NULL,
  expire_at TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Db:
    """Wrapper SQLite mỏng, khoá theo luồng (giống logistics_ext.core.db.Db)."""

    def __init__(self, path: str):
        self.path = path
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    @contextmanager
    def cursor(self):
        with self._lock:
            cur = self._conn.cursor()
            try:
                yield cur
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise
            finally:
                cur.close()

    def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        with self.cursor() as cur:
            cur.execute(sql, tuple(params))
            return cur.lastrowid

    def one(self, sql: str, params: Iterable[Any] = ()) -> Optional[Dict[str, Any]]:
        with self.cursor() as cur:
            cur.execute(sql, tuple(params))
            row = cur.fetchone()
            return dict(row) if row else None

    def all(self, sql: str, params: Iterable[Any] = ()) -> List[Dict[str, Any]]:
        with self.cursor() as cur:
            cur.execute(sql, tuple(params))
            return [dict(r) for r in cur.fetchall()]

    def close(self) -> None:
        with self._lock:
            self._conn.close()


_db: Optional[Db] = None
_db_lock = threading.Lock()


def get_db() -> Db:
    global _db
    with _db_lock:
        if _db is None:
            path = os.environ.get("DISPATCH_DB_PATH") or str(DEFAULT_DB)
            if path != ":memory:":
                Path(path).parent.mkdir(parents=True, exist_ok=True)
            _db = Db(path)
        return _db


def reset_db(path: str = ":memory:") -> Db:
    """Dùng trong test: tạo CSDL mới hoàn toàn và thay thế singleton."""
    global _db
    with _db_lock:
        if _db is not None:
            _db.close()
        _db = Db(path)
        return _db


def now_iso() -> str:
    return _now()
