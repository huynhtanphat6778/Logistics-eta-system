"""Lọc dữ liệu theo vai trò: tài xế (driver) chỉ thấy xe của mình, còn lại (manager) thấy tất cả.

Thiết kế tối giản có chủ đích: phần mở rộng logistics_ext đã có cả hệ thống tài khoản/đăng nhập
riêng (13 bảng, JWT-like token). Thay vì xây một hệ xác thực thứ hai trùng lặp, dispatch_ai nhận
vai trò + vehicle_id qua header HTTP do lớp gọi (giao diện /dispatch hoặc hệ thống xác thực của
logistics_ext) cung cấp. Điều này vẫn thể hiện đúng yêu cầu "phân quyền theo vai trò" mà không
phải sửa hay nhân đôi cơ chế đăng nhập đã có.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..core.config import ROLE_DRIVER, ROLE_MANAGER, VALID_ROLES
from ..core.errors import DispatchError


def resolve_role(role: Optional[str], vehicle_id: Optional[str]) -> str:
    role = (role or ROLE_MANAGER).strip().lower()
    if role not in VALID_ROLES:
        raise DispatchError(400, f"Vai trò không hợp lệ: {role!r} (chỉ chấp nhận {sorted(VALID_ROLES)})")
    if role == ROLE_DRIVER and not vehicle_id:
        raise DispatchError(400, "Vai trò 'driver' bắt buộc phải kèm vehicle_id")
    return role


def filter_trips_for_role(trips: List[Dict[str, Any]], role: str, vehicle_id: Optional[str]) -> List[Dict[str, Any]]:
    if role == ROLE_DRIVER:
        return [t for t in trips if t.get("vehicle_id") == vehicle_id]
    return trips


def filter_reports_for_role(reports: List[Dict[str, Any]], role: str, vehicle_id: Optional[str]) -> List[Dict[str, Any]]:
    if role == ROLE_DRIVER:
        return [r for r in reports if r.get("vehicle_id") == vehicle_id]
    return reports
