"""Tập đặc trưng và cách dựng hàng đặc trưng từ dữ liệu runtime (domain `preprocessing`).

audit 12/2026 (Phase ML-split): tách từ `ml/risk_model.py` cũ — `FEATURES` quyết định cột nào được
dùng cả lúc huấn luyện (`model.train`) lẫn lúc suy luận (`inference.adjusted_level`), nên phải là
MỘT nguồn duy nhất dùng chung cho cả 2 bên, tránh lệch thứ tự cột giữa huấn luyện và suy luận."""

from typing import Optional, Sequence

FEATURES = ["eta", "dist", "speed", "hour", "n_rem", "warn_slow"]


def build_feature_row(*, eta_min: float, dist_km: float, speed_kmh: Optional[float], hour: float,
                      n_rem: int, slow_warning: bool, features: Sequence[str] = FEATURES):
    """Dựng 1 hàng DataFrame, chọn cột theo đúng thứ tự `features` (mặc định `FEATURES` hiện tại,
    nhưng lúc suy luận code gọi hàm này PHẢI truyền `bundle["features"]` — thứ tự cột model THỰC SỰ
    được huấn luyện với, giữ đúng hành vi gốc, đề phòng model cũ lưu khác thứ tự `FEATURES` hiện
    tại). Import `pandas` cục bộ (giống code gốc): module này chỉ cần pandas khi thực sự suy luận,
    không bắt máy chủ luôn phải cài pandas nếu tính năng model rủi ro trễ đang tắt (EXT_RISK_MODEL=0)."""
    import pandas as pd

    return pd.DataFrame([{
        "eta": eta_min, "dist": dist_km, "speed": -1.0 if speed_kmh is None else speed_kmh,
        "hour": hour, "n_rem": n_rem, "warn_slow": int(slow_warning),
    }])[list(features)]
