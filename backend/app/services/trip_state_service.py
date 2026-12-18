"""
Lưu trạng thái chuyến đi (vị trí xe, điểm đã giao, ETA mới nhất).

Trạng thái được ghi vào SQLite nên khởi động lại backend không mất chuyến:
  - Mặc định: backend/data/trips.db (thư mục tự tạo, đã bỏ qua trong .gitignore)
  - Đổi bằng biến môi trường TRIP_DB_PATH (trong backend/.env; đường dẫn tương đối
    tính từ thư mục backend/),
    TRIP_DB_PATH=:memory: = chỉ giữ trong RAM (test dùng cách này).

Mỗi chuyến lưu nguyên dạng JSON trong một dòng của bảng trips; không cần
cài thêm thư viện (sqlite3 có sẵn trong Python).
"""

from __future__ import annotations

import copy
import json
import os
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from math import asin, cos, hypot, radians, sin, sqrt
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.services.stop_rules import CO_LOCATED_STOPS_M, STOP_ARRIVAL_RADIUS_M  # dùng chung với realtime_eta_service

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "trips.db"
VN_TZ = timezone(timedelta(hours=7))
MAX_FUTURE_TIMESTAMP_DRIFT = timedelta(minutes=5)


# Lọc GPS bất thường (12/2026, đo bằng scripts/eval_gps_filter.py trên kịch bản S06_bad_gps):
# điểm nhảy vị trí và toạ độ (0,0) từng làm hệ thống đánh dấu "đã giao" sớm 10-16 phút và ETA sai
# hàng trăm phút. Tốc độ ngụ ý giữa hai lần GPS vượt ngưỡng (sau khi trừ sai số GPS) -> bỏ qua điểm.
GPS_MAX_PLAUSIBLE_SPEED_KMH = 130.0   # trên mức giới hạn cao tốc VN (120 km/h)
GPS_NOISE_ALLOWANCE_M = 50.0          # sai số GPS thông thường ~5-20 m, để dư
GPS_REANCHOR_POINTS = 3               # bấy nhiêu điểm liên tiếp nhất quán với nhau -> tin vị trí mới


def _env_flag(name: str, default: str = "1") -> bool:
    return os.environ.get(name, default).strip() != "0"


class TripNotFoundError(Exception):
    """Không tìm thấy chuyến đi."""


class TripCompletedError(Exception):
    """Chuyến đi đã hoàn thành, không nhận thêm GPS ping."""


def _use_depot_on_first_ping() -> bool:
    """Giả định xe xuất phát từ depot nên dùng đoạn depot -> ping đầu (tắt bằng USE_DEPOT_ON_FIRST_PING=0)."""
    return os.environ.get("USE_DEPOT_ON_FIRST_PING", "1").strip() != "0"


def _parse_utc_timestamp(value: str) -> tuple[datetime, bool]:
    """Chuẩn hóa timestamp ISO 8601 về (UTC datetime, có_múi_giờ_gốc). Naive coi là giờ Việt Nam (UTC+7)."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Timestamp GPS không hợp lệ")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    has_tz = dt.tzinfo is not None
    if not has_tz:
        dt = dt.replace(tzinfo=VN_TZ)
    return dt.astimezone(timezone.utc), has_tz


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)**2
    return R * 2 * asin(sqrt(a))


def _point_to_segment_m(
    plat: float, plng: float, alat: float, alng: float, blat: float, blng: float
) -> float:
    """Khoảng cách nhỏ nhất (mét) từ điểm (plat, plng) tới đoạn thẳng A->B."""
    if alat == blat and alng == blng:
        return haversine(plat, plng, alat, alng) * 1000.0
    m_per_deg_lat = 6371000.0 * 3.141592653589793 / 180.0
    m_per_deg_lng = m_per_deg_lat * cos(radians(plat))
    ax, ay = (alng - plng) * m_per_deg_lng, (alat - plat) * m_per_deg_lat
    bx, by = (blng - plng) * m_per_deg_lng, (blat - plat) * m_per_deg_lat
    dx, dy = bx - ax, by - ay
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return hypot(ax, ay)
    t = max(0.0, min(1.0, -(ax * dx + ay * dy) / len_sq))
    return hypot(ax + t * dx, ay + t * dy)


def _plausible_move(a: Dict[str, Any], b: Dict[str, Any], dt_s: float) -> bool:
    """Xe có thể đi từ a tới b trong dt_s giây không (tốc độ ngụ ý, đã trừ sai số GPS)."""
    if dt_s <= 0:
        return False
    dist_m = haversine(a["lat"], a["lng"], b["lat"], b["lng"]) * 1000.0
    return max(0.0, dist_m - GPS_NOISE_ALLOWANCE_M) / dt_s * 3.6 <= GPS_MAX_PLAUSIBLE_SPEED_KMH


def _gps_outlier_reason(trip: Dict[str, Any], lat: float, lng: float, new_dt: datetime) -> Optional[str]:
    """Lý do bỏ qua điểm GPS (None = hợp lệ). Có thể sửa trip["gps_rejected_recent"]."""
    if abs(lat) < 1e-6 and abs(lng) < 1e-6:
        return "gps_null_island"  # (0,0): giá trị lỗi phổ biến của thiết bị GPS
    last_ts, last = trip.get("last_timestamp"), trip.get("last_location")
    if not last_ts or not last:
        return None  # lần GPS đầu tiên: chưa có mốc thời gian để tính tốc độ
    new = {"lat": lat, "lng": lng, "timestamp": new_dt.isoformat()}
    last_dt, _ = _parse_utc_timestamp(last_ts)
    if _plausible_move(last, new, (new_dt - last_dt).total_seconds()):
        trip.pop("gps_rejected_recent", None)
        return None
    # Không khớp vị trí đã tin trước đó. Nếu nhiều điểm liên tiếp nhất quán với nhau thì có lẽ
    # vị trí cũ mới là điểm sai (vd. lần GPS đầu bị nhảy) -> chấp nhận để không "khoá chết" chuyến.
    recent = list(trip.get("gps_rejected_recent") or [])
    if recent:
        prev = recent[-1]
        prev_dt, _ = _parse_utc_timestamp(prev["timestamp"])
        if not _plausible_move(prev, new, (new_dt - prev_dt).total_seconds()):
            recent = []
    recent.append(new)
    if len(recent) >= GPS_REANCHOR_POINTS:
        trip.pop("gps_rejected_recent", None)
        return None
    trip["gps_rejected_recent"] = recent
    return "gps_outlier_jump"


def last_completed_stop(trip: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Điểm vừa giao gần nhất (điểm COMPLETED cuối cùng trước điểm còn chờ đầu tiên), hoặc None."""
    last = None
    for stop in trip.get("stops", []):
        if stop.get("status") == "PENDING":
            break
        if stop.get("status") == "COMPLETED":
            last = stop
    return last


def _still_at_previous_stop(lat: float, lng: float, stop: Dict[str, Any], anchor: Dict[str, Any]) -> bool:
    """Xe gần điểm vừa giao (hoặc kho) hơn điểm đang xét -> chưa tới điểm đang xét.

    Trường hợp hai điểm giao cách nhau < STOP_ARRIVAL_RADIUS_M: trước đây xe đang giao điểm trước
    là điểm sau cũng bị đánh dấu đã giao (sớm 6-7 phút trong dữ liệu mô phỏng). Hai điểm gần như
    trùng chỗ (cùng toà nhà) vẫn được giao cùng lúc như cũ.
    """
    if haversine(stop["lat"], stop["lng"], anchor["lat"], anchor["lng"]) * 1000.0 <= CO_LOCATED_STOPS_M:
        return False
    return haversine(lat, lng, anchor["lat"], anchor["lng"]) < haversine(lat, lng, stop["lat"], stop["lng"])


# Chuyến mẫu để demo trang "Theo dõi chuyến"; được tạo lại nếu không có trong DB
SAMPLE_TRIP = {
    "trip_id": "TRIP_101",
    "vehicle_id": "TRUCK_01",
    "status": "IN_TRANSIT",
    # 12/2026: kho cũ (10.7691, 106.7064) nằm trên sông Sài Gòn ~34 m theo bản đồ OpenGIS; dời lên bờ,
    # cạnh đường Tôn Đức Thắng (cách mép nước ~33 m, Phường Sài Gòn) — kiểm bằng geo_quality.
    "depot": {"lat": 10.7698, "lng": 106.7061},
    "stops": [
        {"order_id": "ORD_01", "lat": 10.7760, "lng": 106.7062, "status": "COMPLETED"},
        {"order_id": "ORD_02", "lat": 10.7843, "lng": 106.7064, "status": "PENDING"},
        {"order_id": "ORD_03", "lat": 10.8021, "lng": 106.6438, "status": "PENDING"}
    ],
    "last_location": {"lat": 10.7760, "lng": 106.7062},
    "last_timestamp": "2026-11-10T14:10:00Z",
    "current_eta_min": 18.0,
    "remaining_distance_km": 5.2,
    "delay_risk": "on_time"
}

# Các chỉ số tính lại sau mỗi GPS; xóa khi đặt lại chuyến
_LIVE_FIELDS = ("eta_source", "remaining_total_distance_km", "eta_to_last_stop_min", "remaining_geometry",
                "eta_explanation", "gps_rejected_recent", "departed_at", "stop_etas", "eta_stale")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class TripStateStore:
    def __init__(self, db_path: Optional[str] = None):
        path = db_path or os.environ.get("TRIP_DB_PATH") or str(DEFAULT_DB_PATH)
        if path != ":memory:":
            # Đường dẫn tương đối tính từ thư mục backend/, không phụ thuộc nơi chạy uvicorn
            if not Path(path).is_absolute():
                path = str(DEFAULT_DB_PATH.parents[1] / path)
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db_path = path
        self._lock = threading.Lock()
        self._trip_locks: Dict[str, threading.Lock] = {}
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS trips ("
            " trip_id TEXT PRIMARY KEY, data TEXT NOT NULL,"
            " created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
        )
        self._db.commit()
        # Bộ nhớ đệm: endpoint sửa trực tiếp dict của chuyến rồi gọi save()
        self._trips: Dict[str, Dict[str, Any]] = {
            trip_id: json.loads(data)
            for trip_id, data in self._db.execute("SELECT trip_id, data FROM trips")
        }
        if SAMPLE_TRIP["trip_id"] not in self._trips:
            self.save(copy.deepcopy(SAMPLE_TRIP))

    def trip_lock(self, trip_id: str) -> threading.Lock:
        """Khóa riêng theo trip_id để đồng bộ chuỗi đọc -> tính ETA -> lưu cho cùng một chuyến."""
        with self._lock:
            lock = self._trip_locks.get(trip_id)
            if lock is None:
                lock = self._trip_locks[trip_id] = threading.Lock()
            return lock

    # ------------------------------------------------------------------
    # Đọc / ghi
    # ------------------------------------------------------------------
    def _persist_locked(self, trip: Dict[str, Any]) -> None:
        now = _now_iso()
        trip.setdefault("created_at", now)
        trip["updated_at"] = now
        stored = copy.deepcopy(trip)
        self._trips[stored["trip_id"]] = stored
        self._db.execute(
            "INSERT INTO trips (trip_id, data, created_at, updated_at) VALUES (?, ?, ?, ?)"
            " ON CONFLICT(trip_id) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at",
            (stored["trip_id"], json.dumps(stored, ensure_ascii=False), stored["created_at"], now),
        )
        self._db.commit()

    def get_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            trip = self._trips.get(trip_id)
            return copy.deepcopy(trip) if trip is not None else None

    def save(self, trip: Dict[str, Any]) -> None:
        with self._lock:
            self._persist_locked(trip)

    def close(self) -> None:
        with self._lock:
            if getattr(self, "_db", None) is not None:
                self._db.close()
                self._db = None

    def list_trips(self) -> List[Dict[str, Any]]:
        with self._lock:
            trips = [copy.deepcopy(t) for t in self._trips.values()]
        return sorted(trips, key=lambda t: t.get("updated_at") or "", reverse=True)

    def delete_trip(self, trip_id: str) -> bool:
        with self._lock:
            existed = self._trips.pop(trip_id, None) is not None
            self._db.execute("DELETE FROM trips WHERE trip_id = ?", (trip_id,))
            self._db.commit()
        return existed

    # ------------------------------------------------------------------
    # Tạo / đặt lại chuyến
    # ------------------------------------------------------------------
    def create_trip(
        self,
        trip_id: str,
        vehicle_id: str,
        depot: Dict[str, float],
        stops: List[Dict[str, Any]],
        planned_geometry: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        with self._lock:
            if trip_id in self._trips:
                raise KeyError(trip_id)
            trip = {
                "trip_id": trip_id,
                "vehicle_id": vehicle_id,
                "status": "PLANNED",
                "depot": dict(depot),
                "stops": [{**s, "status": "PENDING"} for s in stops],
                "last_location": dict(depot),
                "last_timestamp": None,
                "current_eta_min": 0.0,
                "remaining_distance_km": 0.0,
                "delay_risk": "on_time",
                "planned_geometry": planned_geometry,
            }
            self._persist_locked(trip)
            return copy.deepcopy(self._trips[trip_id])

    def reset_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        """Đưa chuyến về lúc xuất phát (mọi điểm chưa giao) để chạy lại / phát lại."""
        with self._lock:
            trip = self._trips.get(trip_id)
            if not trip:
                return None
            for stop in trip["stops"]:
                stop["status"] = "PENDING"
                stop.pop("completed_at", None)
            trip.update({
                "status": "PLANNED",
                "last_location": dict(trip["depot"]),
                "last_timestamp": None,
                "current_eta_min": 0.0,
                "remaining_distance_km": 0.0,
                "delay_risk": "on_time",
            })
            for field in _LIVE_FIELDS:
                trip.pop(field, None)
            self._persist_locked(trip)
            return copy.deepcopy(trip)

    # ------------------------------------------------------------------
    # GPS
    # ------------------------------------------------------------------
    def process_gps_ping(
        self,
        trip_id: str,
        lat: float,
        lng: float,
        timestamp_str: str,
        device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Cập nhật vị trí và điểm đã giao trong một khóa nguyên tử."""
        new_dt, new_has_tz = _parse_utc_timestamp(timestamp_str)
        now_utc = datetime.now(timezone.utc)
        if new_dt > now_utc + MAX_FUTURE_TIMESTAMP_DRIFT:
            raise ValueError(
                f"Timestamp GPS vượt quá giờ máy chủ hơn {int(MAX_FUTURE_TIMESTAMP_DRIFT.total_seconds() // 60)} phút"
            )

        with self._lock:
            trip = self._trips.get(trip_id)
            if not trip:
                raise TripNotFoundError(f"Không tìm thấy chuyến đi có ID: {trip_id}")

            if trip.get("status") == "COMPLETED":
                completed = [s["order_id"] for s in trip["stops"] if s["status"] == "COMPLETED"]
                return {
                    "trip": copy.deepcopy(trip),
                    "completed_stops": completed,
                    "next_stop": None,
                    "ignored": True,
                    "reason": "trip_completed",
                }

            # Chặn GPS trùng hoặc cũ timestamp (4.5.6)
            if trip["last_timestamp"]:
                last_dt, _ = _parse_utc_timestamp(trip["last_timestamp"])
                if new_dt <= last_dt:
                    if not new_has_tz:
                        raise ValueError(
                            "Tín hiệu GPS không có múi giờ (quy ước UTC+7) có thời gian quy đổi UTC cũ hơn hoặc trùng với tín hiệu trước đó"
                        )
                    raise ValueError("Tín hiệu GPS có timestamp cũ hoặc trùng lặp với thời gian trước đó")

            if _env_flag("GPS_OUTLIER_FILTER"):
                reason = _gps_outlier_reason(trip, lat, lng, new_dt)
                if reason:
                    self._persist_locked(trip)  # lưu các điểm bị loại gần nhất (để neo lại nếu cần)
                    pending = [s for s in trip["stops"] if s["status"] == "PENDING"]
                    return {
                        "trip": copy.deepcopy(trip),
                        "completed_stops": [s["order_id"] for s in trip["stops"] if s["status"] == "COMPLETED"],
                        "next_stop": copy.deepcopy(pending[0]) if pending else None,
                        "ignored": True,
                        "reason": reason,
                    }

            prev_loc = trip.get("last_location")
            has_prev_ping = prev_loc is not None and trip.get("last_timestamp") is not None
            use_segment = has_prev_ping or (prev_loc is not None and _use_depot_on_first_ping())
            disambiguate = _env_flag("STOP_ARRIVAL_DISAMBIGUATION")

            completed = []
            next_stop = None
            blocked_by_pending = False
            anchor = trip.get("depot")  # nơi xe vừa rời: kho, rồi điểm vừa giao gần nhất

            for stop in trip["stops"]:
                if stop["status"] == "COMPLETED":
                    completed.append(stop["order_id"])
                    anchor = stop
                elif stop["status"] == "PENDING":
                    if not blocked_by_pending:
                        if use_segment:
                            dist_m = _point_to_segment_m(
                                stop["lat"], stop["lng"],
                                prev_loc["lat"], prev_loc["lng"],
                                lat, lng,
                            )
                        else:
                            dist_m = haversine(lat, lng, stop["lat"], stop["lng"]) * 1000.0
                        reached = dist_m <= STOP_ARRIVAL_RADIUS_M
                        if reached and disambiguate and anchor is not None:
                            reached = not _still_at_previous_stop(lat, lng, stop, anchor)
                        if reached:
                            stop["status"] = "COMPLETED"
                            stop["completed_at"] = timestamp_str  # giờ tới (giờ GPS), để tính thời gian giao còn lại
                            completed.append(stop["order_id"])
                            anchor = stop
                            continue
                    blocked_by_pending = True
                    if not next_stop:
                        next_stop = stop

            trip["last_location"] = {"lat": lat, "lng": lng}
            trip["last_timestamp"] = timestamp_str
            depot = trip.get("depot")
            # giờ rời kho thật (không phải ping đầu tiên: xe có thể bật GPS lúc còn xếp hàng ở kho)
            if (not trip.get("departed_at") and depot
                    and haversine(lat, lng, depot["lat"], depot["lng"]) * 1000.0 > STOP_ARRIVAL_RADIUS_M):
                trip["departed_at"] = timestamp_str
            if trip["status"] == "PLANNED":
                trip["status"] = "IN_TRANSIT"
            if device_id:
                trip["vehicle_id"] = device_id

            self._persist_locked(trip)

            return {
                "trip": copy.deepcopy(trip),
                "completed_stops": list(completed),
                "next_stop": copy.deepcopy(next_stop),
            }

    def update_live_eta(
        self,
        trip_id: str,
        eta_res: Dict[str, Any],
        is_completed: bool,
    ) -> None:
        """Cập nhật các chỉ số ETA vào chuyến hiện tại dưới khóa."""
        with self._lock:
            trip = self._trips.get(trip_id)
            if not trip:
                return
            trip["current_eta_min"] = eta_res["updated_eta_min"]
            trip["remaining_distance_km"] = eta_res["remaining_distance_km"]
            trip["delay_risk"] = eta_res["delay_risk"]
            trip["eta_source"] = eta_res["source"]
            trip["remaining_total_distance_km"] = eta_res["remaining_total_distance_km"]
            trip["eta_to_last_stop_min"] = eta_res["eta_to_last_stop_min"]
            trip["remaining_geometry"] = eta_res["remaining_geometry"]
            trip["eta_explanation"] = eta_res.get("eta_explanation")
            trip["stop_etas"] = eta_res.get("stop_etas")
            trip.pop("eta_stale", None)
            if is_completed:
                trip["status"] = "COMPLETED"
            self._persist_locked(trip)


trip_state_service = TripStateStore()
