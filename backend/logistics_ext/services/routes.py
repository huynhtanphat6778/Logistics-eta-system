"""Tuyến nhiều điểm: phân công, bắt đầu giao, báo thất bại, theo dõi."""

import secrets
from typing import Any, Dict, List, Optional

from ..adapters import legacy_eta as legacy
from ..core.db import ExtDB, now_iso
from ..core.errors import ExtError
from . import audit
from .alerts import resolve_alerts
from .lifecycle import set_order_status
from .notifications import notify, notify_staff, order_customer_user
from .zones import find_violations


def _check_capacity(db: ExtDB, shipper_id: int, order_ids: List[int]) -> None:
    """P2 (audit 12/2026): chặn gán cho shipper nhiều đơn vượt tải trọng xe.

    multistop_optimizer (backend/src, code gốc) không có ràng buộc tải trọng — không sửa trực
    tiếp theo dặn dò "code gốc không đụng vào trừ khi xác nhận". Thay vào đó kiểm tra ở lớp
    nghiệp vụ TRƯỚC khi gọi optimizer: nếu shipper có xe thật (Fleet management, vehicles.
    capacity_kg) đang gán, tổng khối lượng các đơn trong order_details không được vượt tải
    trọng xe đó. Không có xe gán hoặc xe không khai tải trọng (capacity_kg NULL) thì bỏ qua
    (không đủ dữ liệu để kiểm tra, giữ hành vi cũ).
    """
    vehicle = db.one("SELECT capacity_kg, plate_number FROM vehicles WHERE assigned_shipper_id = ?", (shipper_id,))
    if not vehicle or vehicle["capacity_kg"] is None:
        return
    placeholders = ",".join("?" * len(order_ids))
    total = db.one(
        f"SELECT COALESCE(SUM(weight_kg), 0) AS total_kg FROM order_details WHERE order_id IN ({placeholders})",
        tuple(order_ids),
    )["total_kg"]
    if total > vehicle["capacity_kg"] + 1e-9:
        raise ExtError(
            422,
            f"Tổng khối lượng đơn ({total:g} kg) vượt tải trọng xe {vehicle['plate_number']} "
            f"({vehicle['capacity_kg']:g} kg)",
        )


def _check_restricted_zones(db: ExtDB, shipper_id: int, depot: Dict[str, float], orders: List[Dict[str, Any]]) -> None:
    """"Chọn tuyến theo biển báo" (audit 12/2026): chặn gán tuyến có điểm (kho hoặc điểm giao)
    nằm trong khu vực cấm/giới hạn đối với loại xe đang gán cho shipper (xem services/zones.py).
    Shipper chưa gán xe: bỏ qua (không biết loại xe, không đủ dữ liệu để kiểm tra)."""
    vehicle = db.one("SELECT vehicle_type FROM vehicles WHERE assigned_shipper_id = ?", (shipper_id,))
    if not vehicle:
        return
    points = [("Kho hàng", depot["lat"], depot["lng"])]
    points += [(o["order_code"], o["lat"], o["lng"]) for o in orders]
    violations = find_violations(db, vehicle["vehicle_type"], points)
    if violations:
        detail = "; ".join(f"{v['point']} nằm trong khu vực cấm '{v['zone']}'" for v in violations)
        raise ExtError(422, f"Xe loại {vehicle['vehicle_type']} không được vào một số điểm của tuyến: {detail}")


def create_route(db: ExtDB, staff_user_id: int, *, shipper_id: int, order_ids: List[int],
                 depot: Dict[str, float], optimize: bool) -> Dict[str, Any]:
    if not order_ids:
        raise ExtError(422, "Cần ít nhất một đơn")
    if len(set(order_ids)) != len(order_ids):
        raise ExtError(422, "Danh sách đơn bị trùng")
    if len(order_ids) > legacy.max_stops_per_trip():
        raise ExtError(422, f"Một tuyến tối đa {legacy.max_stops_per_trip()} điểm")

    shipper = db.one("SELECT s.*, u.full_name FROM shippers s JOIN users u ON u.user_id = s.user_id "
                     "WHERE s.shipper_id = ?", (shipper_id,))
    if not shipper:
        raise ExtError(404, "Không tìm thấy shipper")
    if shipper["status"] != "AVAILABLE":
        raise ExtError(409, "Shipper đang bận với tuyến khác")
    orders = []
    for oid in order_ids:
        o = db.one("SELECT * FROM orders WHERE order_id = ?", (oid,))
        if not o:
            raise ExtError(404, f"Không tìm thấy đơn {oid}")
        if o["status"] != "CONFIRMED":
            raise ExtError(409, f"Đơn {o['order_code']} chưa ở trạng thái 'Đã xác nhận'")
        orders.append(o)
    _check_capacity(db, shipper_id, order_ids)
    _check_restricted_zones(db, shipper_id, depot, orders)

    optimized = False
    if optimize:
        seq = legacy.optimize_sequence(depot, orders)
        if seq and sorted(seq) == sorted(o["order_code"] for o in orders):
            by_code = {o["order_code"]: o for o in orders}
            orders = [by_code[c] for c in seq]
            optimized = True

    # Chuyến trong hệ thống ETA cũ: dùng hàm công khai (OSRM tính đường dự kiến, lỗi thì dùng đường thẳng)
    trip_stops = [{"order_id": o["order_code"], "lat": o["lat"], "lng": o["lng"], "deadline": o["deadline"]} for o in orders]
    route_id: Optional[int] = None
    trip_id: Optional[str] = None
    try:
        with db.tx():
            ts = now_iso()
            cur = db.execute(
                "INSERT INTO routes(shipper_id, depot_lat, depot_lng, optimized, created_by, created_at) VALUES (?,?,?,?,?,?)",
                (shipper_id, depot["lat"], depot["lng"], 1 if optimized else 0, staff_user_id, ts))
            route_id = cur.lastrowid
            trip_id = f"RT-{route_id}-{secrets.token_hex(3)}"  # hậu tố ngẫu nhiên: không đụng chuyến cũ nếu DB bị xóa
            legacy.create_trip(trip_id, shipper["vehicle_id"], depot, trip_stops)
            db.execute("UPDATE routes SET trip_id = ? WHERE route_id = ?", (trip_id, route_id))
            for seq_no, o in enumerate(orders, start=1):
                db.execute("INSERT INTO route_stops(route_id, order_id, seq) VALUES (?,?,?)", (route_id, o["order_id"], seq_no))
                set_order_status(db, o["order_id"], "ASSIGNED", staff_user_id, f"Phân công cho {shipper['full_name']}")
            db.execute("UPDATE shippers SET status = 'BUSY' WHERE shipper_id = ?", (shipper_id,))
            notify(db, shipper["user_id"], "ASSIGNMENT", "Bạn được phân công tuyến mới",
                    f"Tuyến #{route_id} gồm {len(orders)} điểm giao.")
            audit.record(db, staff_user_id, "ROUTE_CREATED", "route", route_id,
                        f"Gán cho {shipper['full_name']} ({len(orders)} điểm, optimize={optimize})")
    except BaseException:
        if trip_id:  # không để chuyến mồ côi trong hệ thống ETA cũ
            legacy.delete_trip(trip_id)
        raise
    return get_route(db, route_id)


def get_route(db: ExtDB, route_id: int, with_live: bool = True) -> Dict[str, Any]:
    r = db.one("SELECT r.*, s.vehicle_id, s.user_id AS shipper_user_id, u.full_name AS shipper_name FROM routes r "
               "JOIN shippers s ON s.shipper_id = r.shipper_id JOIN users u ON u.user_id = s.user_id "
               "WHERE r.route_id = ?", (route_id,))
    if not r:
        raise ExtError(404, "Không tìm thấy tuyến")
    r["stops"] = db.all(
        "SELECT rs.seq, rs.status, rs.completed_at, o.order_id, o.order_code, o.delivery_address, o.lat, o.lng, o.deadline "
        "FROM route_stops rs JOIN orders o ON o.order_id = rs.order_id WHERE rs.route_id = ? ORDER BY rs.seq", (route_id,))
    if with_live and r["trip_id"]:
        trip = legacy.get_trip(r["trip_id"])
        if trip:
            r["live"] = {k: trip.get(k) for k in ("status", "last_location", "last_timestamp", "current_eta_min",
                                                 "remaining_distance_km", "delay_risk", "eta_source", "eta_to_last_stop_min")}
    r["open_alerts"] = db.all("SELECT alert_id, order_id, level, eta_min, slack_min, created_at FROM delay_alerts "
                              "WHERE route_id = ? AND status = 'OPEN'", (route_id,))
    return r


def list_routes(db: ExtDB, user: Dict[str, Any]) -> List[Dict[str, Any]]:
    if user["role"] == "shipper":
        rows = db.all("SELECT r.route_id FROM routes r JOIN shippers s ON s.shipper_id = r.shipper_id "
                      "WHERE s.user_id = ? ORDER BY r.route_id DESC", (user["user_id"],))
    else:
        rows = db.all("SELECT route_id FROM routes ORDER BY route_id DESC")
    return [get_route(db, r["route_id"]) for r in rows]


def eta_history(db: ExtDB, route_id: int) -> List[Dict[str, Any]]:
    """eta_logs được ghi mỗi lần nhận GPS nhưng trước đây không ai đọc lại (audit 12/2026) —
    endpoint này trả về lịch sử để vẽ biểu đồ/diễn giải cho tuyến."""
    if not db.one("SELECT 1 FROM routes WHERE route_id = ?", (route_id,)):
        raise ExtError(404, "Không tìm thấy tuyến")
    return db.all(
        "SELECT e.eta_id, e.order_id, o.order_code, e.eta_min, e.remaining_km, e.delay_risk, e.source, "
        "e.confidence, e.recorded_at FROM eta_logs e LEFT JOIN orders o ON o.order_id = e.order_id "
        "WHERE e.route_id = ? ORDER BY e.recorded_at", (route_id,))


def owned_route(db: ExtDB, user: Dict[str, Any], route_id: int) -> Dict[str, Any]:
    r = get_route(db, route_id, with_live=False)
    if r["shipper_user_id"] != user["user_id"]:
        raise ExtError(403, "Tuyến này không thuộc về bạn")
    return r


def start_route(db: ExtDB, user: Dict[str, Any], route_id: int) -> Dict[str, Any]:
    with db.tx():
        r = owned_route(db, user, route_id)
        if r["status"] != "PLANNED":
            raise ExtError(409, "Tuyến không ở trạng thái chờ bắt đầu")
        db.execute("UPDATE routes SET status = 'IN_PROGRESS', started_at = ? WHERE route_id = ?", (now_iso(), route_id))
        for s in r["stops"]:
            if s["status"] == "PENDING":
                set_order_status(db, s["order_id"], "IN_DELIVERY", user["user_id"], "Shipper bắt đầu giao")
                notify(db, order_customer_user(db, s["order_id"]), "STATUS_UPDATE", "Đơn hàng đang được giao",
                        f"Đơn {s['order_code']} đang trên đường giao đến bạn.", s["order_id"])
    return get_route(db, route_id)


def finish_route_if_done(db: ExtDB, route_id: int, shipper_id: int) -> None:
    if db.one("SELECT 1 FROM route_stops WHERE route_id = ? AND status = 'PENDING'", (route_id,)):
        return
    db.execute("UPDATE routes SET status = 'COMPLETED', completed_at = ? WHERE route_id = ? AND status = 'IN_PROGRESS'",
               (now_iso(), route_id))
    db.execute("UPDATE shippers SET status = 'AVAILABLE' WHERE shipper_id = ?", (shipper_id,))


def fail_stop(db: ExtDB, user: Dict[str, Any], route_id: int, order_id: int, reason: str) -> Dict[str, Any]:
    with db.tx():
        route = owned_route(db, user, route_id)
        if route["status"] != "IN_PROGRESS":
            raise ExtError(409, "Tuyến chưa bắt đầu hoặc đã kết thúc")
        stop = next((s for s in route["stops"] if s["order_id"] == order_id), None)
        if not stop or stop["status"] != "PENDING":
            raise ExtError(409, "Điểm giao không còn ở trạng thái chờ giao")
        db.execute("UPDATE route_stops SET status = 'FAILED', completed_at = ? WHERE route_id = ? AND order_id = ?",
                   (now_iso(), route_id, order_id))
        set_order_status(db, order_id, "FAILED", user["user_id"], reason)
        resolve_alerts(db, order_id)
        legacy.mark_trip_stop(route["trip_id"], stop["order_code"], "FAILED")
        text = f"Đơn {stop['order_code']} giao thất bại. Lý do: {reason}"
        notify_staff(db, "DELIVERY_FAILED", "Giao hàng thất bại", text, order_id)  # nhân viên
        notify(db, order_customer_user(db, order_id), "DELIVERY_FAILED", "Giao hàng thất bại", text, order_id)  # khách hàng
        finish_route_if_done(db, route_id, route["shipper_id"])
    return get_route(db, route_id)


def monitor(db: ExtDB) -> List[Dict[str, Any]]:
    rows = db.all("SELECT route_id FROM routes WHERE status IN ('PLANNED','IN_PROGRESS') ORDER BY route_id DESC")
    return [get_route(db, r["route_id"]) for r in rows]
