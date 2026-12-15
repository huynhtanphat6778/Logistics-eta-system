"""Cầu nối DUY NHẤT sang hệ thống ETA có sẵn (`app/`). Chỉ gọi hàm công khai, không sửa mã nguồn cũ.
Nếu hệ thống cũ đổi giao diện, chỉ file này cần chỉnh."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import HTTPException

from app.schemas.gps import GpsIngestRequest
from app.services.realtime_eta_service import parse_timestamp  # noqa: F401  (xuất lại cho các service)
from app.services.trip_state_service import trip_state_service

from ..core.config import MAX_OPTIMIZE_STOPS
from ..core.errors import ExtError

logger = logging.getLogger("logistics_ext")


def max_stops_per_trip() -> int:
    from app.api.v1.trips import _max_stops_per_trip
    return _max_stops_per_trip()


def create_trip(trip_id: str, vehicle_id: str, depot: Dict[str, float], stops: List[Dict[str, Any]]) -> None:
    """Tạo chuyến trong hệ thống ETA cũ (OSRM tính đường dự kiến, lỗi thì dùng đường thẳng)."""
    from app.api.v1.trips import TripCreateRequest, create_trip as create_trip_endpoint
    try:
        create_trip_endpoint(TripCreateRequest.model_validate(
            {"trip_id": trip_id, "vehicle_id": vehicle_id, "depot": depot, "stops": stops}))
    except HTTPException as exc:
        raise ExtError(exc.status_code, str(exc.detail))


def delete_trip(trip_id: str) -> bool:
    """True nếu đã xoá, False nếu trip_id không tồn tại."""
    with trip_state_service.trip_lock(trip_id):
        return trip_state_service.delete_trip(trip_id)


def get_trip_status(trip_id: str) -> Dict[str, Any]:
    """Trạng thái chuyến hiện tại (vị trí, ETA, rủi ro trễ...) — dùng cho cả REST polling cũ và WS mới."""
    from app.api.v1.endpoints import get_trip_status as get_trip_status_endpoint
    try:
        return get_trip_status_endpoint(trip_id).model_dump(mode="json")
    except HTTPException as exc:
        raise ExtError(exc.status_code, str(exc.detail))


def get_trip(trip_id: str) -> Optional[Dict[str, Any]]:
    return trip_state_service.get_trip(trip_id)


def ingest_gps(*, trip_id: str, device_id: str, lat: float, lng: float, speed_kmh: Optional[float], timestamp: str):
    """Kiểm tra hợp lệ GPS, ghi nhận điểm đã giao và tính ETA + rủi ro trễ bằng hệ thống cũ."""
    from app.api.v1.endpoints import ingest_gps_telemetry
    try:
        return ingest_gps_telemetry(GpsIngestRequest(
            trip_id=trip_id, device_id=device_id, lat=lat, lng=lng, speed_kmh=speed_kmh, timestamp=timestamp))
    except HTTPException as exc:
        raise ExtError(exc.status_code, str(exc.detail))


def mark_trip_stop(trip_id: Optional[str], order_code: str, status: str) -> None:
    """Đánh dấu điểm dừng (FAILED/CANCELLED) trong chuyến cũ bằng các hàm công khai của kho trạng thái."""
    if not trip_id:
        return
    with trip_state_service.trip_lock(trip_id):
        trip = trip_state_service.get_trip(trip_id)
        if not trip:
            return
        for s in trip["stops"]:
            if s["order_id"] == order_code:
                s["status"] = status
        if not any(s["status"] == "PENDING" for s in trip["stops"]):
            trip["status"] = "COMPLETED"
        trip_state_service.save(trip)


def optimize_sequence(depot: Dict[str, float], orders: List[Dict[str, Any]]) -> Optional[List[str]]:
    """Dùng bộ tối ưu của hệ thống cũ (/routes/multistop). Lỗi hoặc ngoài 2..5 điểm: trả None (giữ thứ tự nhập)."""
    if len(orders) > MAX_OPTIMIZE_STOPS or len(orders) < 2:
        return None
    from app.api.v1.endpoints import plan_multistop_route
    from app.schemas.route import MultistopRequest
    now = datetime.now(timezone.utc)
    points = []
    for o in orders:
        pt = {"order_id": o["order_code"], "lat": o["lat"], "lng": o["lng"], "service_s": o["service_s"]}
        if o["deadline"]:
            pt["deadline_s"] = max(0.0, (parse_timestamp(o["deadline"]) - now).total_seconds())
        points.append(pt)
    try:
        req = MultistopRequest.model_validate({"depot": depot, "delivery_points": points, "return_to_depot": False,
                                               "start_time_s": 0.0})
        return list(plan_multistop_route(req).optimized_sequence)
    except Exception as exc:  # noqa: BLE001 - tối ưu chỉ là bước phụ, lỗi thì giữ thứ tự gốc
        logger.warning("Không tối ưu được thứ tự giao, giữ thứ tự nhập: %s", exc)
        return None
