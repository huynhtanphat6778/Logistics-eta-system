"""Health check thực chất cho tầng mở rộng /ext (khác /health gốc ở app/main.py vốn chỉ trả về
chuỗi tĩnh, không kiểm tra gì).

audit 12/2026 (Phase monitoring, backend-architecture.md "Infrastructure: ... monitoring"): quy mô
đồ án này không cần một hệ thống monitoring nặng (Prometheus/Grafana/OpenTelemetry) — chỉ cần biết
nhanh "hệ thống có đang hoạt động đúng không" khi vận hành thủ công hoặc khi CI/script khác muốn
kiểm tra trước khi coi là đã khởi động xong. Logging có cấu trúc (timestamp, level, tên logger) đã
có sẵn từ `app/main.py` (`logging.basicConfig(...)`, chạy trước khi `logistics_ext` được nạp) — mọi
`logger.info/exception(...)` trong `logistics_ext/` đã thừa hưởng định dạng đó, không cần cấu hình
thêm ở đây."""

import time
from typing import Any, Dict

from ...core.db import ExtDB
from .notifications import notification_queue

_START_TIME = time.time()


def _check_database(db: ExtDB) -> Dict[str, Any]:
    try:
        db.one("SELECT 1")
        return {"ok": True}
    except Exception as exc:  # noqa: BLE001 - health check: báo lỗi, không để sập cả endpoint
        return {"ok": False, "error": str(exc)}


def _check_risk_model() -> Dict[str, Any]:
    # Import cục bộ: tránh bắt máy chủ luôn phải cài sklearn/joblib khi tính năng này đang tắt
    # (mặc định tắt — xem logistics_ext/ml/risk_model/data.py).
    from ...ml import risk_model

    if not risk_model.enabled():
        return {"enabled": False}
    bundle = risk_model.load()
    return {"enabled": True, "loaded": bundle is not None}


def check(db: ExtDB) -> Dict[str, Any]:
    """Không raise — health check phải luôn trả lời được dù 1 phần hệ thống đang lỗi, để người vận
    hành biết CHÍNH XÁC phần nào hỏng thay vì chỉ thấy request health check bị lỗi 500."""
    checks = {
        "database": _check_database(db),
        "notification_queue": {"ok": True, "pending": notification_queue.size()},
        "risk_model": _check_risk_model(),
    }
    healthy = checks["database"]["ok"] and checks["notification_queue"]["ok"]
    return {
        "status": "ok" if healthy else "degraded",
        "uptime_seconds": round(time.time() - _START_TIME, 1),
        "checks": checks,
    }
