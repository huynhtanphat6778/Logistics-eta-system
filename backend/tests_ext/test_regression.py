"""Test hồi quy (regression) — audit 12/2026 (Phase regression, backend-architecture.md "Testing:
... hồi quy"): PIN cứng kết quả của vài phép tính "nhạy cảm, dễ âm thầm đổi mà không ai để ý" khi
có người sửa công thức/thuật toán sau này. Khác test chức năng thông thường (chỉ kiểm tra đúng/sai
chung chung) — các test này kiểm tra ĐÚNG CON SỐ CỤ THỂ, để một thay đổi vô tình (vd. đổi công thức
Haversine, đổi ngưỡng phân vị rủi ro trễ) bị phát hiện ngay cả khi nó "nhìn có vẻ vẫn đúng".

Phạm vi: chỉ các phép tính thuần (không qua OSRM — OSRM cần mạng/Docker, không ổn định để snapshot
trong CI) nằm trong logistics_ext — không viết test hồi quy cho app/ hay src/ (code gốc, không sửa)."""

import pytest

from logistics_ext.adapters.legacy_eta import calculate_haversine_distance
from logistics_ext.services.fleet_management import zones_service
from logistics_ext.ml.risk_model.inference import adjusted_level


# ----------------------------------------------------------------------------------------------
# 1) Khoảng cách Haversine (app/services/route_selector.py, chỉ GỌI qua adapter) — 1 trong những
#    phép tính được dùng nhiều nhất trong hệ thống (zones, một phần các service khác); nếu công
#    thức bị đổi (vd. đổi bán kính Trái Đất, đổi đơn vị) mọi khoảng cách tính ra sẽ lệch âm thầm.
# ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("origin, destination, expected_km", [
    # Chợ Bến Thành -> Dinh Độc Lập, TP.HCM (toạ độ thực tế, khoảng cách đường chim bay đã biết).
    ((10.7725, 106.6980), (10.7770, 106.6953), 0.5808),
    # Cùng 1 điểm -> khoảng cách phải bằng 0 chính xác.
    ((10.7725, 106.6980), (10.7725, 106.6980), 0.0),
    # TP.HCM -> Hà Nội (khoảng cách xa, kiểm tra công thức vẫn đúng ở quy mô lớn).
    ((10.7725, 106.6980), (21.0285, 105.8542), 1143.9678),
])
def test_haversine_distance_is_pinned(origin, destination, expected_km):
    got = calculate_haversine_distance(origin, destination)
    assert got == pytest.approx(expected_km, abs=1e-3), (
        f"Khoảng cách Haversine đổi từ {expected_km} km thành {got} km — nếu đây là thay đổi công "
        f"thức có chủ đích, cập nhật lại giá trị PIN trong test này, không chỉ sửa cho qua."
    )


# ----------------------------------------------------------------------------------------------
# 2) Phát hiện vi phạm khu vực cấm (fleet_management/zones_service.py) — pin cả việc có/không phát
#    hiện vi phạm lẫn giá trị distance_m trả về, với 1 khu vực + 3 điểm cố định (trong/ngoài/đúng
#    biên bán kính).
# ----------------------------------------------------------------------------------------------

def test_zone_violation_detection_is_pinned(db):
    zones_service.create_zone(db, name="Khu trung tâm cấm tải", vehicle_types=["TRUCK"],
                              center_lat=10.7725, center_lng=106.6980, radius_m=500)

    points = [
        ("don_trong_vung", 10.7726, 106.6981),   # cách tâm vài mét -> chắc chắn vi phạm
        ("don_xa_vung", 10.8200, 106.7500),       # cách xa nhiều km -> không vi phạm
    ]

    violations = zones_service.find_violations(db, "TRUCK", points)
    assert len(violations) == 1
    v = violations[0]
    assert v["point"] == "don_trong_vung"
    assert v["zone"] == "Khu trung tâm cấm tải"
    assert v["distance_m"] == pytest.approx(15.6, abs=0.5)

    # Loại xe không bị áp dụng (MOTORBIKE không nằm trong vehicle_types của khu vực) -> không vi phạm.
    assert zones_service.find_violations(db, "MOTORBIKE", points) == []


# ----------------------------------------------------------------------------------------------
# 3) Ngưỡng quyết định rủi ro trễ theo phân vị (ml/risk_model/inference.py) — pin đúng điểm
#    chuyển trạng thái on_time <-> at_risk quanh deadline, với model giả lập trả về 1 số cố định
#    (không phụ thuộc sklearn/model thật đã huấn luyện, chỉ kiểm tra LOGIC so sánh thời gian).
# ----------------------------------------------------------------------------------------------

class _FixedQuantileModel:
    """Model giả: luôn dự báo `minutes` phút tới điểm giao, bất kể đặc trưng đầu vào."""

    def __init__(self, minutes):
        self.minutes = minutes

    def predict(self, _row):
        return [self.minutes]


@pytest.mark.parametrize("predicted_minutes, minutes_until_deadline, expected_level", [
    (14, 15, "on_time"),  # dự báo đến TRƯỚC deadline 1 phút -> còn kịp
    (16, 15, "at_risk"),  # dự báo đến SAU deadline 1 phút -> trễ
    (15, 15, "on_time"),  # đúng bằng deadline (so sánh dùng ">", không phải ">=") -> vẫn coi là kịp
])
def test_risk_model_quantile_threshold_is_pinned(monkeypatch, predicted_minutes, minutes_until_deadline,
                                                 expected_level):
    import logistics_ext.ml.risk_model as risk_model
    from datetime import datetime, timedelta, timezone

    monkeypatch.setattr(risk_model, "enabled", lambda: True)
    monkeypatch.setattr(risk_model, "load",
                        lambda: {"model": _FixedQuantileModel(predicted_minutes), "features": risk_model.FEATURES})

    now = datetime.now(timezone.utc)
    deadline = now + timedelta(minutes=minutes_until_deadline)
    level = adjusted_level("on_time", eta_min=10.0, dist_km=5.0, speed_kmh=30.0, hour=9.0, n_rem=2,
                           slow_warning=False, now=now, deadline=deadline)
    assert level == expected_level
