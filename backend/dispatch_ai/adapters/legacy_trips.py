"""DUY NHẤT nơi dispatch_ai đọc dữ liệu từ hệ thống ETA cũ (trip_state_service).

Chỉ gọi các hàm công khai đã có sẵn, KHÔNG sửa app/, src/, eta_model/.
Nếu chữ ký hàm của hệ thống cũ đổi, chỉ cần sửa file này.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.services.trip_state_service import trip_state_service


def list_trips() -> List[Dict[str, Any]]:
    """Trả về bản sao danh sách chuyến đi hiện có (không chỉnh sửa trực tiếp)."""
    return [dict(t) for t in trip_state_service.list_trips()]


def get_trip(trip_id: str) -> Dict[str, Any] | None:
    trip = trip_state_service.get_trip(trip_id)
    return dict(trip) if trip else None
