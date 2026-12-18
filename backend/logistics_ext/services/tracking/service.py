"""Theo dõi GPS: ghi nhận vị trí, ETA, điểm đã giao và cập nhật cảnh báo trễ."""

import threading
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from ...adapters import legacy_eta as legacy
from ...core.db import ExtDB, now_iso
from ...core.errors import ExtError
from ...ml import risk_model
import logging

from ..risk_management.alerts_service import resolve_alerts, update_alert
from ..route_optimization import reopt_service as reopt
from ..route_optimization.routes_service import finish_route_if_done, get_route, owned_route
from ..shared.lifecycle import set_order_status
from ..shared.notifications import notify, order_customer_user

logger = logging.getLogger("logistics_ext")


_route_locks: Dict[int, threading.Lock] = defaultdict(threading.Lock)


def record_gps(db: ExtDB, user: Dict[str, Any], route_id: int, *, lat: float, lng: float,
               speed_kmh: Optional[float], timestamp: Optional[str]) -> Dict[str, Any]:
    route = owned_route(db, user, route_id)
    if route["status"] != "IN_PROGRESS":
        raise ExtError(409, "Tuyến chưa bắt đầu hoặc đã kết thúc")
    ts = timestamp or datetime.now(timezone.utc).isoformat()
    with _route_locks[route_id]:
        # hệ thống ETA cũ kiểm tra hợp lệ GPS, ghi nhận điểm đã giao, tính ETA và rủi ro trễ
        resp = legacy.ingest_gps(trip_id=route["trip_id"], device_id=route["vehicle_id"], lat=lat, lng=lng,
                                 speed_kmh=speed_kmh, timestamp=ts)
        if resp.ignored:
            return {"ignored": True, "reason": resp.reason, "route": get_route(db, route_id)}
        with db.tx():
            sync_after_gps(db, route, resp, lat, lng, speed_kmh, ts)
    return {"ignored": False, "delay_risk": resp.delay_risk, "updated_eta_min": resp.updated_eta_min,
            "next_stop": resp.next_stop_id, "completed_stops": resp.completed_stops, "message": resp.message,
            "route": get_route(db, route_id)}


def sync_after_gps(db: ExtDB, route: Dict[str, Any], resp, lat: float, lng: float, speed, ts: str) -> None:
    route_id = route["route_id"]
    db.execute("INSERT INTO gps_locations(route_id, shipper_id, lat, lng, speed_kmh, recorded_at, created_at) "
               "VALUES (?,?,?,?,?,?,?)", (route_id, route["shipper_id"], lat, lng, speed, ts, now_iso()))

    done_codes = set(resp.completed_stops)
    for s in route["stops"]:
        if s["status"] == "PENDING" and s["order_code"] in done_codes:
            db.execute("UPDATE route_stops SET status = 'COMPLETED', completed_at = ? WHERE route_id = ? AND order_id = ?",
                       (now_iso(), route_id, s["order_id"]))
            set_order_status(db, s["order_id"], "DELIVERED", route["shipper_user_id"], "Xe đã tới điểm giao")
            resolve_alerts(db, s["order_id"])
            notify(db, order_customer_user(db, s["order_id"]), "STATUS_UPDATE", "Giao hàng thành công",
                    f"Đơn {s['order_code']} đã được giao thành công.", s["order_id"])

    next_code = resp.next_stop_id if resp.next_stop_id and resp.next_stop_id != "FINISHED" else None
    next_order = db.one("SELECT order_id, deadline FROM orders WHERE order_code = ?", (next_code,)) if next_code else None
    confidence = resp.eta_explanation.confidence if resp.eta_explanation else None
    db.execute("INSERT INTO eta_logs(route_id, order_id, eta_min, remaining_km, delay_risk, source, confidence, recorded_at) "
               "VALUES (?,?,?,?,?,?,?,?)",
               (route_id, next_order["order_id"] if next_order else None, resp.updated_eta_min,
                resp.remaining_distance_km, resp.delay_risk, resp.source, confidence, ts))

    if next_order:
        update_alert(db, route_id, next_order, resp, ts,
                     level=_risk_level(db, route, resp, lat, lng, speed, ts, next_order, done_codes))
    finish_route_if_done(db, route_id, route["shipper_id"])
    if db.one("SELECT 1 FROM route_stops WHERE route_id = ? AND status = 'PENDING'", (route_id,)):
        try:  # P0 (audit 12/2026): nối delay_risk_detector + replan() vào luồng GPS thật; không
              # để lỗi ở bước đánh giá (vd. OSRM chập chờn) làm hỏng việc ghi nhận GPS chính
            reopt.evaluate_and_maybe_suggest(db, get_route(db, route_id))
        except Exception:
            logger.exception("Đánh giá rủi ro trễ/đề xuất tính lại thất bại cho tuyến %s", route_id)


_HISTORY_POINTS = 400  # ~33 phút nếu GPS mỗi 5 giây: đủ cho cửa sổ 5 phút và thời gian đứng yên


def _gps_history_features(db: ExtDB, route: Dict[str, Any], lat: float, lng: float, now) -> Dict[str, float]:
    """Đặc trưng lịch sử GPS cho model rủi ro (cùng hàm với lúc huấn luyện). Lỗi -> {} (model dùng NaN)."""
    try:
        rows = db.all("SELECT lat, lng, recorded_at FROM gps_locations WHERE route_id = ? "
                      "ORDER BY gps_id DESC LIMIT ?", (route["route_id"], _HISTORY_POINTS))[::-1]
        history = [(legacy.parse_timestamp(r["recorded_at"]), r["lat"], r["lng"]) for r in rows]
        trip = legacy.get_trip(route["trip_id"]) if route.get("trip_id") else None
        geometry = (trip or {}).get("planned_geometry") or {}
        planned = [(c[1], c[0]) for c in geometry.get("coordinates") or []] if geometry.get("type") == "LineString" else None
        return risk_model.gps_history_features(history, lat, lng, now, planned)
    except Exception:  # noqa: BLE001 - đặc trưng phụ, không được làm hỏng việc ghi nhận GPS
        logger.exception("Không tính được đặc trưng lịch sử GPS cho tuyến %s", route.get("route_id"))
        return {}


def _risk_level(db: ExtDB, route: Dict[str, Any], resp, lat: float, lng: float, speed, ts: str,
                next_order: Dict[str, Any], done_codes) -> str:
    """Mức rủi ro dùng để mở cảnh báo: mô hình phân vị nếu bật (EXT_RISK_MODEL=1), nếu không thì mức của hệ thống cũ."""
    if not risk_model.enabled() or not next_order["deadline"]:
        return resp.delay_risk
    now = legacy.parse_timestamp(ts)
    local = now.astimezone(timezone(timedelta(hours=7)))
    n_rem = sum(1 for s in route["stops"] if s["status"] == "PENDING" and s["order_code"] not in done_codes)
    return risk_model.adjusted_level(resp.delay_risk, eta_min=resp.updated_eta_min, dist_km=resp.remaining_distance_km,
                                     speed_kmh=speed, hour=local.hour + local.minute / 60, n_rem=n_rem,
                                     slow_warning=resp.traffic_delay_warning, now=now,
                                     deadline=legacy.parse_timestamp(next_order["deadline"]),
                                     history_features=_gps_history_features(db, route, lat, lng, now))
