"""Tập đặc trưng và cách dựng hàng đặc trưng từ dữ liệu runtime (domain `preprocessing`).

audit 12/2026 (Phase ML-split): tách từ `ml/risk_model.py` cũ — `FEATURES` quyết định cột nào được
dùng cả lúc huấn luyện (`model.train`) lẫn lúc suy luận (`inference.adjusted_level`), nên phải là
MỘT nguồn duy nhất dùng chung cho cả 2 bên, tránh lệch thứ tự cột giữa huấn luyện và suy luận.

12/2026 (nâng cấp độ chính xác): thêm 3 đặc trưng từ lịch sử GPS của tuyến (`GPS_HISTORY_FEATURES`),
tính bằng `gps_history_features()` — dùng chung cho lúc huấn luyện (scripts/eval_risk_features.py,
scripts/train_risk_model.py) và lúc chạy (services/tracking/service.py). Đo bằng
scripts/eval_risk_features.py: MAE dự báo giờ tới 2.06 -> 1.92 phút (KTC95% của chênh lệch
-0.23..-0.05, tách theo chuyến), recall không đổi, báo nhầm 0.200 -> 0.194. Model đã huấn luyện trước
đó (chỉ 6 đặc trưng) vẫn dùng được: cột được chọn theo `bundle["features"]` của chính model đó."""

import math
from datetime import datetime
from typing import Iterable, Optional, Sequence, Tuple

BASE_FEATURES = ["eta", "dist", "speed", "hour", "n_rem", "warn_slow"]
GPS_HISTORY_FEATURES = ["stationary_min", "speed_5m_kmh", "off_route_m"]
FEATURES = BASE_FEATURES + GPS_HISTORY_FEATURES

STATIONARY_RADIUS_M = 40.0   # xe "đứng yên" nếu chưa ra khỏi bán kính này (nhiễu GPS ~5-20 m)
SPEED_WINDOW_S = 300.0       # tốc độ trung bình theo dịch chuyển trong 5 phút gần nhất


def _m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    k = math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot((lat2 - lat1) * 111320.0, (lon2 - lon1) * 111320.0 * k)


def _dist_to_polyline_m(lat: float, lon: float, pts: Sequence[Tuple[float, float]]) -> float:
    """Khoảng cách (m) từ điểm tới đường gấp khúc pts [(lat, lon), ...], xấp xỉ phẳng."""
    if len(pts) < 2:
        return float("nan")
    k = math.cos(math.radians(lat))
    px, py = lon * k * 111320.0, lat * 111320.0
    best = float("inf")
    for (alat, alon), (blat, blon) in zip(pts, pts[1:]):
        ax, ay = alon * k * 111320.0, alat * 111320.0
        bx, by = blon * k * 111320.0, blat * 111320.0
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        best = min(best, math.hypot(px - (ax + t * dx), py - (ay + t * dy)))
    return best


def gps_history_features(history: Iterable[Tuple[datetime, float, float]], lat: float, lon: float, now: datetime,
                         planned: Optional[Sequence[Tuple[float, float]]] = None) -> dict:
    """Đặc trưng từ lịch sử GPS đã nhận của tuyến (gồm cả điểm hiện tại), theo thứ tự thời gian tăng dần.

    history: [(thời điểm, lat, lon), ...]; planned: tuyến dự kiến [(lat, lon), ...] hoặc None.
    Thiếu dữ liệu -> NaN (HistGradientBoosting xử lý được giá trị thiếu)."""
    hist = list(history)
    stationary_s = 0.0
    for t, la, lo in reversed(hist):
        if _m(lat, lon, la, lo) > STATIONARY_RADIUS_M:
            break
        stationary_s = (now - t).total_seconds()
    speed_5m = float("nan")
    if hist:
        back = next((h for h in reversed(hist) if (now - h[0]).total_seconds() >= SPEED_WINDOW_S), hist[0])
        span = (now - back[0]).total_seconds()
        if span > 0:
            speed_5m = _m(back[1], back[2], lat, lon) / span * 3.6
    return {
        "stationary_min": max(0.0, stationary_s) / 60.0,
        "speed_5m_kmh": speed_5m,
        "off_route_m": _dist_to_polyline_m(lat, lon, planned) if planned else float("nan"),
    }


def build_feature_row(*, eta_min: float, dist_km: float, speed_kmh: Optional[float], hour: float,
                      n_rem: int, slow_warning: bool, features: Sequence[str] = FEATURES,
                      history_features: Optional[dict] = None):
    """Dựng 1 hàng DataFrame, chọn cột theo đúng thứ tự `features` (mặc định `FEATURES` hiện tại,
    nhưng lúc suy luận code gọi hàm này PHẢI truyền `bundle["features"]` — thứ tự cột model THỰC SỰ
    được huấn luyện với, giữ đúng hành vi gốc, đề phòng model cũ lưu khác thứ tự `FEATURES` hiện
    tại). `history_features`: kết quả `gps_history_features()`; thiếu -> NaN. Import `pandas` cục bộ
    (giống code gốc): module này chỉ cần pandas khi thực sự suy luận, không bắt máy chủ luôn phải
    cài pandas nếu tính năng model rủi ro trễ đang tắt (EXT_RISK_MODEL=0)."""
    import pandas as pd

    extra = {k: float("nan") for k in GPS_HISTORY_FEATURES}
    extra.update(history_features or {})
    return pd.DataFrame([{
        "eta": eta_min, "dist": dist_km, "speed": -1.0 if speed_kmh is None else speed_kmh,
        "hour": hour, "n_rem": n_rem, "warn_slow": int(slow_warning), **extra,
    }])[list(features)]
