import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
for p in (BACKEND, BACKEND / "src"):
    sys.path.insert(0, str(p))

os.environ["TRIP_DB_PATH"] = ":memory:"
os.environ.setdefault("OSRM_BASE_URL", "http://127.0.0.1:9")   # OSRM tắt: hệ thống dùng ETA dự phòng
os.environ["OSRM_CACHE_TTL_S"] = "0"
os.environ["EXT_DB_PATH"] = ":memory:"
os.environ["DISPATCH_DB_PATH"] = ":memory:"
os.environ.pop("ANTHROPIC_API_KEY", None)  # mặc định test bằng đường rule-based, không gọi mạng

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _close_stores():
    yield
    from app.services.trip_state_service import trip_state_service
    trip_state_service.close()


@pytest.fixture(autouse=True)
def _isolate_trip_store():
    """trip_state_service là singleton toàn tiến trình (có sẵn 1 chuyến mẫu TRIP_101).

    Xoá mọi chuyến do từng test tạo thêm sau khi test đó chạy xong, để các test không
    va chạm trip_id với nhau và không phụ thuộc thứ tự chạy.
    """
    from app.services.trip_state_service import trip_state_service

    # Chuyến mẫu có sẵn (TRIP_101) dùng mốc thời gian cố định trong quá khứ xa, nên luôn bị tính
    # là "im lặng" nếu còn IN_TRANSIT. Đánh dấu hoàn tất để không làm nhiễu các test "Hôm nay".
    sample = trip_state_service.get_trip("TRIP_101")
    if sample and sample.get("status") != "COMPLETED":
        sample["status"] = "COMPLETED"
        trip_state_service.save(sample)

    before = {t["trip_id"] for t in trip_state_service.list_trips()}
    yield
    after = {t["trip_id"] for t in trip_state_service.list_trips()}
    for trip_id in after - before:
        trip_state_service.delete_trip(trip_id)


@pytest.fixture()
def dispatch_db():
    from dispatch_ai.core.db import reset_db
    d = reset_db(":memory:")
    yield d
    d.close()


@pytest.fixture()
def client(dispatch_db):
    from dispatch_ai.main import app
    return TestClient(app)


@pytest.fixture()
def make_trip():
    """Tạo nhanh một chuyến trong trip_state_service để test đọc qua adapter."""
    from app.services.trip_state_service import trip_state_service

    def _make(trip_id="TRIP_T1", vehicle_id="TRUCK_A", stops=None, status="PLANNED"):
        stops = stops or [{"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING"}]
        trip = trip_state_service.create_trip(
            trip_id=trip_id,
            vehicle_id=vehicle_id,
            depot={"lat": 10.76, "lng": 106.69},
            stops=stops,
            planned_geometry=None,
        )
        trip["status"] = status
        trip_state_service.save(trip)
        return trip

    return _make
