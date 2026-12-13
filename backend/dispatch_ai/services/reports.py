"""Lưu trữ, xoá mềm (thùng rác), và xuất Excel cho các báo cáo lý do trễ."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from ..core.config import TRASH_RETENTION_DAYS
from ..core.db import Db, now_iso
from ..core.errors import DispatchError


def create_report(db: Db, *, trip_id: str, stop_order_id: Optional[str], vehicle_id: Optional[str],
                   raw_message: str, reason: str, extra_minutes: Optional[float], source: str) -> Dict[str, Any]:
    report_id = db.execute(
        """INSERT INTO delay_reports
           (trip_id, stop_order_id, vehicle_id, raw_message, reason, extra_minutes, source, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (trip_id, stop_order_id, vehicle_id, raw_message, reason, extra_minutes, source, now_iso()),
    )
    return db.one("SELECT * FROM delay_reports WHERE report_id = ?", (report_id,))


def list_reports(db: Db, trip_id: Optional[str] = None) -> List[Dict[str, Any]]:
    if trip_id:
        return db.all("SELECT * FROM delay_reports WHERE trip_id = ? ORDER BY report_id DESC", (trip_id,))
    return db.all("SELECT * FROM delay_reports ORDER BY report_id DESC")


def soft_delete_report(db: Db, report_id: int) -> None:
    row = db.one("SELECT * FROM delay_reports WHERE report_id = ?", (report_id,))
    if not row:
        raise DispatchError(404, f"Không tìm thấy báo cáo trễ có ID: {report_id}")
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=TRASH_RETENTION_DAYS)
    db.execute(
        "INSERT INTO trash (entity_type, entity_id, payload_json, deleted_at, expire_at) VALUES (?, ?, ?, ?, ?)",
        ("delay_report", report_id, json.dumps(row), now.isoformat(), expire.isoformat()),
    )
    db.execute("DELETE FROM delay_reports WHERE report_id = ?", (report_id,))


def list_trash(db: Db) -> List[Dict[str, Any]]:
    return db.all("SELECT * FROM trash ORDER BY trash_id DESC")


def restore_from_trash(db: Db, trash_id: int) -> Dict[str, Any]:
    row = db.one("SELECT * FROM trash WHERE trash_id = ?", (trash_id,))
    if not row:
        raise DispatchError(404, f"Không tìm thấy mục thùng rác có ID: {trash_id}")
    payload = json.loads(row["payload_json"])
    db.execute(
        """INSERT INTO delay_reports
           (report_id, trip_id, stop_order_id, vehicle_id, raw_message, reason, extra_minutes, source, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (payload["report_id"], payload["trip_id"], payload["stop_order_id"], payload["vehicle_id"],
         payload["raw_message"], payload["reason"], payload["extra_minutes"], payload["source"],
         payload["created_at"]),
    )
    db.execute("DELETE FROM trash WHERE trash_id = ?", (trash_id,))
    return db.one("SELECT * FROM delay_reports WHERE report_id = ?", (payload["report_id"],))


def purge_expired_trash(db: Db, now: Optional[datetime] = None) -> int:
    now = now or datetime.now(timezone.utc)
    expired = db.all("SELECT trash_id FROM trash WHERE expire_at <= ?", (now.isoformat(),))
    for row in expired:
        db.execute("DELETE FROM trash WHERE trash_id = ?", (row["trash_id"],))
    return len(expired)


REPORT_COLUMNS = ["report_id", "trip_id", "stop_order_id", "vehicle_id", "raw_message",
                   "reason", "extra_minutes", "source", "created_at"]


def export_reports_xlsx_bytes(db: Db) -> bytes:
    """Xuất Excel; nếu thiếu gói openpyxl, trả về CSV dạng bytes (vẫn mở được bằng Excel)."""
    rows = list_reports(db)
    try:
        from openpyxl import Workbook
    except ImportError:
        import csv
        import io
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(REPORT_COLUMNS)
        for r in rows:
            writer.writerow([r.get(c) for c in REPORT_COLUMNS])
        return buf.getvalue().encode("utf-8-sig")

    wb = Workbook()
    ws = wb.active
    ws.title = "Bao cao tre"
    ws.append(REPORT_COLUMNS)
    for r in rows:
        ws.append([r.get(c) for c in REPORT_COLUMNS])
    import io
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
