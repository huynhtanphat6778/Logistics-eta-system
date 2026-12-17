"""Hồ sơ shipper: duyệt/từ chối đăng ký, khoá/mở khoá, cập nhật hồ sơ, workload (domain
`fleet_management`).

audit 12/2026 (Phase 4, backend-architecture.md mục 2): tách ra từ `services/accounts.py` cũ —
phần này phục vụ domain `fleet_management` (quản lý đội xe/shipper), khác với phần đăng
ký/đăng nhập/token ở lại `services/authentication/service.py`. `public_user()` được dùng lại
(import) từ `authentication.service` thay vì định nghĩa lại — tránh trùng lặp 1 hàm dùng chung
giữa 2 domain (xem nhận xét ở backend-architecture.md)."""

from typing import Any, Dict, List

from ...core.db import ExtDB
from ...core.errors import ExtError
from ..authentication.service import public_user


def list_pending_shippers(db: ExtDB) -> list[Dict[str, Any]]:
    """Shipper tự đăng ký, chưa được nhân viên duyệt (is_active = 0)."""
    rows = db.all(
        "SELECT u.user_id FROM users u JOIN roles r ON r.role_id = u.role_id "
        "WHERE r.role_name = 'shipper' AND u.is_active = 0 ORDER BY u.created_at",
    )
    return [public_user(db, r["user_id"]) for r in rows]


def _pending_shipper_or_404(db: ExtDB, shipper_id: int) -> Dict[str, Any]:
    row = db.one(
        "SELECT u.user_id FROM users u JOIN shippers s ON s.user_id = u.user_id "
        "JOIN roles r ON r.role_id = u.role_id WHERE s.shipper_id = ? AND r.role_name = 'shipper' AND u.is_active = 0",
        (shipper_id,),
    )
    if not row:
        raise ExtError(404, "Không có shipper đang chờ duyệt với mã này")
    return row


def approve_shipper(db: ExtDB, shipper_id: int) -> Dict[str, Any]:
    row = _pending_shipper_or_404(db, shipper_id)
    with db.tx():
        db.execute("UPDATE users SET is_active = 1 WHERE user_id = ?", (row["user_id"],))
    return public_user(db, row["user_id"])


def _active_shipper_or_404(db: ExtDB, shipper_id: int) -> Dict[str, Any]:
    row = db.one(
        "SELECT u.user_id FROM users u JOIN shippers s ON s.user_id = u.user_id "
        "JOIN roles r ON r.role_id = u.role_id WHERE s.shipper_id = ? AND r.role_name = 'shipper'",
        (shipper_id,),
    )
    if not row:
        raise ExtError(404, "Không tìm thấy shipper")
    return row


def set_shipper_locked(db: ExtDB, shipper_id: int, locked: bool) -> Dict[str, Any]:
    """Khoá/mở khoá tài khoản shipper ĐANG HOẠT ĐỘNG (khác approve/reject, dành cho shipper tự
    đăng ký chưa được duyệt lần đầu). Dùng khi shipper nghỉ việc, vi phạm, hoặc cần tạm ngưng."""
    row = _active_shipper_or_404(db, shipper_id)
    with db.tx():
        db.execute("UPDATE users SET is_active = ? WHERE user_id = ?", (0 if locked else 1, row["user_id"]))
    return public_user(db, row["user_id"])


def update_shipper_profile(db: ExtDB, shipper_id: int, *, full_name=None,
                           phone=None, vehicle_id=None) -> Dict[str, Any]:
    row = _active_shipper_or_404(db, shipper_id)
    with db.tx():
        if full_name is not None or phone is not None:
            db.execute("UPDATE users SET full_name = COALESCE(?, full_name), phone = COALESCE(?, phone) "
                      "WHERE user_id = ?", (full_name, phone, row["user_id"]))
        if vehicle_id is not None:
            if not vehicle_id.strip():
                raise ExtError(422, "Shipper cần có mã xe (vehicle_id)")
            db.execute("UPDATE shippers SET vehicle_id = ? WHERE shipper_id = ?", (vehicle_id.strip(), shipper_id))
    return public_user(db, row["user_id"])


def shipper_workload(db: ExtDB, shipper_id: int) -> Dict[str, Any]:
    """Tuyến đang chạy (nếu có) và thống kê cơ bản, giúp nhân viên biết shipper nào đang rảnh/bận
    trước khi phân tuyến mới (bổ sung cho shippers.status vốn chỉ có AVAILABLE/BUSY)."""
    _active_shipper_or_404(db, shipper_id)
    current = db.one(
        "SELECT route_id, status, started_at FROM routes WHERE shipper_id = ? AND status = 'IN_PROGRESS'",
        (shipper_id,),
    )
    counts = db.all("SELECT status, COUNT(*) AS n FROM routes WHERE shipper_id = ? GROUP BY status", (shipper_id,))
    return {
        "shipper_id": shipper_id,
        "current_route": current,
        "route_counts": {c["status"]: c["n"] for c in counts},
    }


def reject_shipper(db: ExtDB, shipper_id: int) -> None:
    row = _pending_shipper_or_404(db, shipper_id)
    with db.tx():
        # Tài khoản đang chờ duyệt chưa từng đăng nhập/giao việc được nên xoá hẳn là an toàn
        # (khác với khoá 1 tài khoản đang hoạt động — không làm vậy ở đây).
        db.execute("DELETE FROM shippers WHERE user_id = ?", (row["user_id"],))
        db.execute("DELETE FROM users WHERE user_id = ?", (row["user_id"],))


# audit 12/2026 (Phase 3.1, F-03): chuyển từ api/auth.py vào đây (api/ không viết SQL).
def list_shippers(db: ExtDB, include_locked: bool = False) -> List[Dict[str, Any]]:
    where = "" if include_locked else "WHERE u.is_active = 1"
    return db.all(
        f"SELECT s.shipper_id, s.vehicle_id, s.status, u.full_name, u.phone, u.is_active FROM shippers s "
        f"JOIN users u ON u.user_id = s.user_id {where} ORDER BY s.shipper_id")
