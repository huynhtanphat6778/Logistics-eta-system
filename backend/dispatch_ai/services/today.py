"""Tính năng 1: Bảng "Hôm nay" — chuyến quá hạn, sắp đến hạn, và chuyến "im lặng" (mất liên lạc GPS).

Chỉ đọc dữ liệu qua adapters.legacy_trips, không sửa hệ thống cũ.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ..adapters import legacy_trips
from ..core.config import DUE_SOON_THRESHOLD_MIN, SILENT_GPS_THRESHOLD_MIN


def _parse_iso(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _pending_stops(trip: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [s for s in trip.get("stops", []) if s.get("status") != "COMPLETED"]


def _trip_overdue_due_soon(trip: Dict[str, Any], now: datetime) -> Dict[str, List[Dict[str, Any]]]:
    overdue, due_soon = [], []
    for stop in _pending_stops(trip):
        deadline = _parse_iso(stop.get("deadline"))
        if deadline is None:
            continue
        minutes_left = (deadline - now).total_seconds() / 60.0
        entry = {**stop, "minutes_to_deadline": round(minutes_left, 1)}
        if minutes_left < 0:
            overdue.append(entry)
        elif minutes_left <= DUE_SOON_THRESHOLD_MIN:
            due_soon.append(entry)
    return {"overdue": overdue, "due_soon": due_soon}


def _is_silent(trip: Dict[str, Any], now: datetime) -> Optional[float]:
    if trip.get("status") != "IN_TRANSIT":
        return None
    last_ts = _parse_iso(trip.get("last_timestamp"))
    if last_ts is None:
        return None
    silent_minutes = (now - last_ts).total_seconds() / 60.0
    if silent_minutes >= SILENT_GPS_THRESHOLD_MIN:
        return round(silent_minutes, 1)
    return None


def build_today_summary(now: Optional[datetime] = None) -> Dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    trips = legacy_trips.list_trips()

    rows: List[Dict[str, Any]] = []
    for trip in trips:
        od = _trip_overdue_due_soon(trip, now)
        silent_minutes = _is_silent(trip, now)
        if not od["overdue"] and not od["due_soon"] and silent_minutes is None:
            continue
        rows.append({
            "trip_id": trip["trip_id"],
            "vehicle_id": trip.get("vehicle_id"),
            "status": trip.get("status"),
            "delay_risk": trip.get("delay_risk"),
            "overdue_stops": od["overdue"],
            "due_soon_stops": od["due_soon"],
            "silent_minutes": silent_minutes,
        })

    return {
        "generated_at": now.isoformat(),
        "total_trips": len(trips),
        "trips_overdue": sum(1 for r in rows if r["overdue_stops"]),
        "trips_due_soon": sum(1 for r in rows if r["due_soon_stops"]),
        "trips_silent": sum(1 for r in rows if r["silent_minutes"] is not None),
        "rows": rows,
    }
