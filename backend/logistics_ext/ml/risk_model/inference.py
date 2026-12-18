"""Quyết định mức rủi ro trễ lúc runtime bằng model đã huấn luyện (domain `inference`).

audit 12/2026 (Phase ML-split): tách từ `ml/risk_model.py` cũ. Lưu ý quan trọng: `adjusted_level()`
KHÔNG gọi `model.load()` trực tiếp (import tĩnh), mà import `logistics_ext.ml.risk_model` (gói
`risk_model`, tức file `__init__.py` của chính gói chứa module này) bên trong hàm rồi gọi
`_pkg.load()` — để `tests_ext/test_risk_model.py` có thể tiếp tục
`monkeypatch.setattr(risk_model, "load", ...)` như trước khi tách (toàn bộ hành vi test giả lập
model vẫn hoạt động y như cũ, không phải sửa test: patch được đặt lên `__init__.py`, và hàm này tra
cứu `load` lại đúng chỗ đó mỗi lần gọi). Import bên trong hàm (không phải đầu file) để tránh import
vòng — lúc `inference.py` được nạp, `__init__.py` của gói `risk_model` có thể chưa nạp xong; gọi
`import ...` bên trong hàm thì chỉ chạy lúc `adjusted_level()` thực sự được gọi, khi đó gói cha
chắc chắn đã nạp xong."""

import logging
from datetime import timedelta
from typing import Optional

logger = logging.getLogger(__name__)


def adjusted_level(legacy_level: str, *, eta_min: float, dist_km: float, speed_kmh: Optional[float],
                   hour: float, n_rem: int, slow_warning: bool, now, deadline,
                   history_features: Optional[dict] = None) -> str:
    """Trả về mức rủi ro (on_time/at_risk/late). Không bật hoặc thiếu dữ liệu: giữ mức của hệ thống cũ.

    history_features: kết quả `preprocessing.gps_history_features()` (bỏ trống -> NaN cho model mới,
    không ảnh hưởng model cũ chỉ có 6 đặc trưng)."""
    from .. import risk_model as _pkg  # xem docstring module: để monkeypatch _pkg.load vẫn có hiệu lực
    from .preprocessing import build_feature_row

    if not _pkg.enabled() or deadline is None or legacy_level == "late":
        return legacy_level
    bundle = _pkg.load()
    if bundle is None:
        return legacy_level
    try:
        row = build_feature_row(eta_min=eta_min, dist_km=dist_km, speed_kmh=speed_kmh, hour=hour,
                                n_rem=n_rem, slow_warning=slow_warning, features=bundle["features"],
                                history_features=history_features)
        q_arrival = float(bundle["model"].predict(row)[0])
    except Exception:  # noqa: BLE001
        logger.exception("Dự báo phân vị thất bại, dùng quy tắc cũ")
        return legacy_level
    q_arrival = max(q_arrival, eta_min * 0.0)  # không âm
    return "at_risk" if now + timedelta(minutes=q_arrival) > deadline else "on_time"
