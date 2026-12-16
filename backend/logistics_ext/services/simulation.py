"""What-if simulation (audit 12/2026, Phase 2.H): cho nhân viên/shipper xem trước tác động của
một kịch bản lên các điểm CÒN LẠI của một tuyến, mà KHÔNG đổi gì trong dữ liệu thật (route_stops,
reopt_suggestions...) — chỉ đọc và tính toán bằng OSRM + multistop_optimizer (backend/src, code
gốc, chỉ import không sửa), y hệt cách services/reopt.py đã làm với luồng GPS thật.

3 kịch bản hỗ trợ trong bản đầu tiên này (khớp các ví dụ "A" trong bản yêu cầu):
  - vehicle_delay : xe trễ X phút ngay bây giờ -> ETA/trễ hạn các điểm còn lại thay đổi ra sao,
                    GIỮ NGUYÊN thứ tự hiện có (không phải lúc nào trễ cũng đáng đảo thứ tự).
  - remove_order  : bỏ một điểm khỏi tuyến (vd. khách huỷ) -> các điểm còn lại nhanh hơn bao nhiêu.
  - add_order     : thêm một điểm giả định (toạ độ + hạn chót) -> tìm vị trí chèn TỐT NHẤT trong
                    các điểm còn lại (dùng multistop_optimizer.optimize, không chỉ chèn vào cuối)
                    và cho biết tổng thời gian/số đơn trễ thay đổi ra sao.

CHƯA làm trong bản này (ghi rõ để không ai tưởng đã có): "đổi shipper/xe cho một đơn" và "xe
không còn khả dụng" — cả hai đụng tới NHIỀU tuyến/shipper cùng lúc, phức tạp hơn hẳn so với mô
phỏng một tuyến đơn lẻ, để lại cho một đợt sau.

"Apply" (thực sự đổi thứ tự dựa trên kết quả mô phỏng) CHƯA làm trong bản này: remove_order/
add_order cần thêm/bớt điểm khỏi route_stops, mà hệ thống ETA cũ (app/services/trip_state_service.py,
backend/src/trip_tracker.py — code gốc) khởi tạo danh sách điểm cố định lúc tạo chuyến, không có
cách đổi giữa chừng — cùng giới hạn đã ghi trong services/exceptions.py và PR trước. vehicle_delay
không đổi tập điểm nên có thể "áp dụng" được, nhưng không có gì để áp dụng (không đổi thứ tự) —
chỉ mang tính thông tin. Nhân viên muốn tính lại thứ tự thật vẫn dùng luồng reopt-suggestions sẵn
có (duyệt/từ chối) nếu hệ thống tự đề xuất, hoặc GPS tiếp theo sẽ tự đánh giá lại."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.services.multistop_optimizer import (CostConfig, GeoStop, NoFeasibleOrderError, Stop, evaluate_order,
                                               matrices_from_osrm, optimize)
from app.services.osrm_client import OsrmClient, OsrmConfig, OsrmError
from osm.routing.osrm_config import osrm_base_url, osrm_timeout_s

from ..adapters import legacy_eta as legacy
from ..core.db import ExtDB
from ..core.errors import ExtError
from .routes import get_route

SCENARIOS = ("vehicle_delay", "remove_order", "add_order")

_COST_CFG = CostConfig(late_weight=3.0, time_weight=1.0, risk_margin=0.0, min_improvement=0.0)


def _osrm_client() -> OsrmClient:
    return OsrmClient(OsrmConfig.from_sources(base_url=osrm_base_url(), max_attempts=2, timeout_s=osrm_timeout_s(5.0)))


def _origin(route: Dict[str, Any]) -> tuple:
    """Vị trí bắt đầu tính ETA: vị trí GPS mới nhất nếu tuyến đang chạy và đã có GPS, ngược lại
    kho hàng (tuyến chưa bắt đầu, hoặc đã bắt đầu nhưng chưa gửi điểm GPS nào)."""
    if route.get("trip_id"):
        trip = legacy.get_trip(route["trip_id"])
        if trip and trip.get("last_location"):
            return (trip["last_location"]["lat"], trip["last_location"]["lng"])
    return (route["depot_lat"], route["depot_lng"])


def _geo_stop(s: Dict[str, Any]) -> GeoStop:
    deadline_s = None
    if s.get("deadline"):
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        deadline_s = max(0.0, (legacy.parse_timestamp(s["deadline"]) - now).total_seconds())
    return GeoStop(s["order_code"], s["lat"], s["lng"], 0.0, deadline_s)


def _plan_to_dict(plan) -> Optional[Dict[str, Any]]:
    if plan is None:
        return None
    return {
        "sequence": plan.sequence,
        "total_time_s": plan.total_time_s,
        "total_distance_m": plan.total_distance_m,
        "late_count": plan.late_count,
        "total_lateness_s": plan.total_lateness_s,
        "stops": [
            {"order_code": r.order_id, "eta_min": round(r.complete_s / 60, 1),
            "deadline_s": r.deadline_s, "late": r.late, "lateness_s": r.lateness_s}
            for r in plan.stops
        ],
    }


def simulate(db: ExtDB, user: Dict[str, Any], route_id: int, *, scenario: str,
            vehicle_delay_min: Optional[float] = None, remove_order_id: Optional[int] = None,
            add_order: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if scenario not in SCENARIOS:
        raise ExtError(422, f"Kịch bản không hợp lệ: {scenario}")
    route = get_route(db, route_id, with_live=False)
    if user["role"] == "shipper" and route["shipper_user_id"] != user["user_id"]:
        raise ExtError(403, "Tuyến này không thuộc về bạn")
    if route["status"] not in ("PLANNED", "IN_PROGRESS"):
        raise ExtError(409, "Tuyến đã kết thúc hoặc đã huỷ, không còn gì để mô phỏng")

    pending = [s for s in route["stops"] if s["status"] == "PENDING"]
    if not pending:
        raise ExtError(409, "Tuyến không còn điểm nào để mô phỏng")
    origin = _origin(route)
    baseline_geo = [_geo_stop(s) for s in pending]

    if scenario == "remove_order":
        if remove_order_id is None:
            raise ExtError(422, "Cần remove_order_id")
        target = next((s for s in pending if s["order_id"] == remove_order_id), None)
        if not target:
            raise ExtError(404, "Đơn này không ở trạng thái chờ giao trên tuyến")
        scenario_geo = [g for g in baseline_geo if g.order_id != target["order_code"]]
        if not scenario_geo:
            raise ExtError(409, "Đây là điểm cuối cùng còn lại, không còn gì để mô phỏng sau khi bỏ")
    elif scenario == "add_order":
        if not add_order or "lat" not in add_order or "lng" not in add_order:
            raise ExtError(422, "Cần add_order gồm lat, lng (và deadline tuỳ chọn)")
        if len(baseline_geo) + 1 > legacy.max_stops_per_trip():
            raise ExtError(422, f"Thêm điểm sẽ vượt giới hạn {legacy.max_stops_per_trip()} điểm/tuyến")
        new_stop = _geo_stop({"order_code": "__NEW__", "lat": add_order["lat"], "lng": add_order["lng"],
                              "deadline": add_order.get("deadline")})
        scenario_geo = baseline_geo + [new_stop]
    else:  # vehicle_delay
        if vehicle_delay_min is None or vehicle_delay_min < 0:
            raise ExtError(422, "Cần vehicle_delay_min >= 0")
        scenario_geo = baseline_geo

    try:
        client = _osrm_client()
        base_tm, base_dm = matrices_from_osrm(client, origin, baseline_geo)
        if scenario_geo is baseline_geo:
            scen_tm, scen_dm = base_tm, base_dm
        else:
            scen_tm, scen_dm = matrices_from_osrm(client, origin, scenario_geo)
    except OsrmError as exc:
        raise ExtError(503, f"Không lấy được dữ liệu OSRM để mô phỏng: {exc}")

    base_stops = [Stop(g.order_id, i + 1, g.service_s, g.deadline_s) for i, g in enumerate(baseline_geo)]
    baseline_plan = evaluate_order(base_stops, base_tm, base_dm, False, 0.0, 0.0, 0)

    if scenario == "vehicle_delay":
        scenario_stops = base_stops
        scenario_plan = evaluate_order(scenario_stops, scen_tm, scen_dm, False, vehicle_delay_min * 60, 0.0, 0)
    elif scenario == "remove_order":
        scenario_stops = [Stop(g.order_id, i + 1, g.service_s, g.deadline_s) for i, g in enumerate(scenario_geo)]
        scenario_plan = evaluate_order(scenario_stops, scen_tm, scen_dm, False, 0.0, 0.0, 0)
    else:  # add_order: tìm thứ tự tốt nhất gồm cả điểm mới, không chỉ chèn vào cuối
        scenario_stops = [Stop(g.order_id, i + 1, g.service_s, g.deadline_s) for i, g in enumerate(scenario_geo)]
        try:
            opt = optimize(scen_tm, scenario_stops, scen_dm, return_to_depot=False, cost=_COST_CFG)
            scenario_plan = opt.optimal
        except NoFeasibleOrderError:
            scenario_plan = None

    baseline = _plan_to_dict(baseline_plan)
    result = _plan_to_dict(scenario_plan)
    delta = None
    if baseline and result:
        delta = {
            "time_s": result["total_time_s"] - baseline["total_time_s"],
            "distance_m": (result["total_distance_m"] - baseline["total_distance_m"])
            if result["total_distance_m"] is not None and baseline["total_distance_m"] is not None else None,
            "late_count": result["late_count"] - baseline["late_count"],
        }
    return {
        "route_id": route_id, "scenario": scenario,
        "baseline": baseline, "result": result, "delta": delta,
        "feasible": result is not None,
    }
