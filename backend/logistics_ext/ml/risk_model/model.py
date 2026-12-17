"""Định nghĩa, huấn luyện và nạp (có cache) model rủi ro trễ (domain `model`).

audit 12/2026 (Phase ML-split): tách từ `ml/risk_model.py` cũ — chỉ phần huấn luyện/nạp model,
không gồm cấu hình bật/tắt hay vị trí file (`data.py`), không gồm cách dựng đặc trưng
(`preprocessing.py`), không gồm logic quyết định mức rủi ro (`inference.py`)."""

import logging
import threading
from typing import Any, Dict, Optional

from . import data as risk_data
from .preprocessing import FEATURES

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_cache: Dict[str, Any] = {}


def train(df, quantile: float = 0.85):
    """df có các cột FEATURES và `actual` (phút tới điểm giao thực tế). Trả về dict model để lưu bằng joblib."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    m = HistGradientBoostingRegressor(loss="quantile", quantile=quantile, max_depth=3, max_iter=150,
                                      learning_rate=0.06, min_samples_leaf=20, random_state=0)
    m.fit(df[FEATURES], df["actual"])
    return {"model": m, "features": FEATURES, "quantile": quantile, "rows": int(len(df))}


def load() -> Optional[Dict[str, Any]]:
    path = risk_data.model_path()
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None
    with _lock:
        hit = _cache.get(str(path))
        if hit and hit[0] == mtime:
            return hit[1]
        try:
            import joblib
            bundle = joblib.load(path)
        except Exception:  # noqa: BLE001 - file hỏng/khác phiên bản: dùng quy tắc cũ
            logger.exception("Không nạp được model rủi ro trễ: %s", path)
            return None
        _cache[str(path)] = (mtime, bundle)
        return bundle
