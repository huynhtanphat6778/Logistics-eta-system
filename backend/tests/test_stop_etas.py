"""ETA từng điểm còn lại (stop_etas) cho bản đồ điều phối: khớp đúng ETA điểm tiếp theo / điểm cuối đã tính,
không có mô hình mới. OSRM tắt trong conftest nên chạy nhánh dự phòng."""
from app.services.realtime_eta_service import calculate_realtime_eta_and_risk

NOW = "2026-11-10T08:00:00+07:00"
STOPS = [
    {"order_id": "A", "lat": 10.7800, "lng": 106.7000, "service_s": 300.0, "deadline": "2026-11-10T09:00:00+07:00"},
    {"order_id": "B", "lat": 10.7900, "lng": 106.7000, "service_s": 300.0, "deadline": "2026-11-10T08:05:00+07:00"},
    {"order_id": "C", "lat": 10.8000, "lng": 106.7000, "service_s": 300.0},
]


def test_stop_etas_match_next_and_last_and_grow_along_the_route(monkeypatch):
    monkeypatch.setenv("ETA_SERVICE_TIME", "1")
    res = calculate_realtime_eta_and_risk(10.7700, 106.7000, STOPS, 3.0, NOW)   # xe chậm: có phạt
    etas = res["stop_etas"]
    assert [e["order_id"] for e in etas] == ["A", "B", "C"]
    assert etas[0]["eta_min"] == res["updated_eta_min"] and etas[-1]["eta_min"] == res["eta_to_last_stop_min"]
    assert etas[0]["eta_min"] < etas[1]["eta_min"] < etas[2]["eta_min"]
    assert etas[0]["distance_km"] == res["remaining_distance_km"]
    assert etas[-1]["distance_km"] == res["remaining_total_distance_km"]
    assert etas[0]["delay_risk"] == res["delay_risk"] == "on_time"
    assert etas[1]["delay_risk"] == "late"        # hạn 08:05, theo hạn riêng của điểm B


def test_no_stop_etas_when_trip_done():
    assert calculate_realtime_eta_and_risk(10.77, 106.70, [], None, NOW)["stop_etas"] == []
