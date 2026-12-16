"""
Dự báo ETA cho các tuyến ứng viên (dùng trong POST /api/v1/routes/compare).

    from eta_model.inference.route_eta_model import predict_route_etas
    etas = predict_route_etas(routes, departure_time)
    # routes: [{"distance_km": 5.3, "osrm_duration_min": 9.8, ...}, ...]
    # etas:   [14.2, 15.0, ...]  (phút)  hoặc None nếu model không dùng được

Hàm không bao giờ raise: lỗi nào cũng trả về None để backend quay về thời gian OSRM.
"""

from __future__ import annotations

import json
import logging
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock

import joblib

from eta_model.inference.eta_features import PEAK_HOURS, build_feature_frame

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "route_eta_model.joblib"
METRICS_PATH = Path(__file__).resolve().parents[1] / "models" / "route_eta_model.metrics.json"

# Giới hạn an toàn cho hệ số kẹt xe dự báo (ETA / thời gian OSRM), dùng khi model
# không lưu ratio_range. Thời gian OSRM ở TP.HCM có thể thấp hơn thực tế 3-5 lần
# vào giờ cao điểm, nên không đặt trần quá thấp.
MIN_RATIO, MAX_RATIO = 0.5, 8.0

VN_TZ = timezone(timedelta(hours=7))

_cache: dict = {}
_lock = Lock()


def load_model(path: Path = MODEL_PATH):
    """Nạp model một lần, nạp lại nếu file .joblib thay đổi (sau khi train lại)."""
    path = Path(path)
    try:
        mtime = path.stat().st_mtime
    except FileNotFoundError:
        logger.warning("Không tìm thấy model ETA: %s", path)
        return None
    with _lock:
        cached = _cache.get(path)
        if cached and cached[0] == mtime:
            return cached[1]
        try:
            bundle = joblib.load(path)
        except Exception:  # file hỏng, khác phiên bản sklearn...
            logger.exception("Không nạp được model ETA: %s", path)
            return None
        _cache[path] = (mtime, bundle)
        return bundle


def model_info(path: Path = MODEL_PATH) -> dict | None:
    bundle = load_model(path)
    if bundle is None:
        return None
    return {key: bundle.get(key) for key in ("version", "trained_at", "reference", "metrics")}


def predict_route_etas(routes: list[dict], departure_time: datetime, path: Path = MODEL_PATH):
    """Trả về danh sách ETA (phút) theo đúng thứ tự `routes`, hoặc None nếu không dự báo được."""
    if not routes:
        return None
    bundle = load_model(path)
    if bundle is None:
        return None
    # Giờ khởi hành có múi giờ (vd. ...Z) -> đổi về giờ Việt Nam, vì model học theo giờ địa phương
    if departure_time.tzinfo is not None:
        departure_time = departure_time.astimezone(VN_TZ).replace(tzinfo=None)
    try:
        reference = [float(route["osrm_duration_min"]) for route in routes]
        distances = [float(route["distance_km"]) for route in routes]
        if any(not math.isfinite(v) or v <= 0 for v in reference + distances):
            return None
        features = build_feature_frame([departure_time] * len(routes), distances, reference)
        ratios = bundle["model"].predict(features[bundle["features"]])
    except Exception:
        logger.exception("Dự báo ETA bằng model thất bại")
        return None

    low, high = bundle.get("ratio_range") or (MIN_RATIO, MAX_RATIO)
    etas = []
    for ref, ratio in zip(reference, ratios):
        ratio = min(max(float(ratio), low), high)
        etas.append(round(ref * ratio, 1))
    return etas


def get_route_uncertainty_min(route_id: str | None, metrics_path: Path = METRICS_PATH) -> float | None:
    """Đọc sai số dự kiến (MAE leave_one_route_out) cho nhóm tuyến R1/R3 từ metrics JSON, không hard-code."""
    if not route_id:
        return None
    rid = str(route_id).upper()
    if rid not in {"R1", "R3"}:
        return None
    try:
        data = json.loads(Path(metrics_path).read_text(encoding="utf-8"))
        loor = data.get("metrics", {}).get("leave_one_route_out", {})
        mae = loor.get(rid, {}).get("rf_new_ratio", {}).get("mae_min")
        return float(mae) if mae is not None else None
    except Exception:
        return None


def get_model_uncertainty_min(metrics_path: Path = METRICS_PATH) -> float | None:
    """Sai số trung bình (MAE, phút) của model đo trên tập time-split holdout
    (metrics.time_split.overall.rf_new_ratio.mae_min) — không gắn với route cụ thể nào, nên dùng
    được cho MỌI dự báo (khác get_route_uncertainty_min ở trên chỉ có cho route_id "R1"/"R3" từ
    leave_one_route_out). Đọc từ file metrics đã có sẵn (route_eta_model.metrics.json, ghi lúc
    train), không tính lại / không train lại model. None nếu file thiếu hoặc thiếu trường này —
    gọi nơi dùng tự quyết định bỏ qua khoảng tin cậy thay vì bịa số (xem Implementation Rule 6)."""
    try:
        data = json.loads(Path(metrics_path).read_text(encoding="utf-8"))
        overall = data.get("metrics", {}).get("time_split", {}).get("overall", {})
        mae = overall.get("rf_new_ratio", {}).get("mae_min")
        return float(mae) if mae is not None else None
    except Exception:
        return None


def inspect_eta_prediction(
    routes: list[dict], departure_time: datetime, path: Path = MODEL_PATH
) -> dict:
    """Kiểm tra xem ratio dự báo có bị kẹp biên hoặc nằm ngoài vùng dữ liệu huấn luyện hay không."""
    if not routes:
        return {"ratio_clamped": False, "out_of_domain": False, "is_peak": False}
    dep_local = (
        departure_time.astimezone(VN_TZ).replace(tzinfo=None)
        if departure_time.tzinfo is not None
        else departure_time
    )
    is_peak = dep_local.hour in PEAK_HOURS
    bundle = load_model(path)
    if bundle is None:
        return {"ratio_clamped": False, "out_of_domain": False, "is_peak": is_peak}

    try:
        reference = [float(r["osrm_duration_min"]) for r in routes]
        distances = [float(r["distance_km"]) for r in routes]
        if any(not math.isfinite(v) or v <= 0 for v in reference + distances):
            return {"ratio_clamped": False, "out_of_domain": True, "is_peak": is_peak}

        features = build_feature_frame([dep_local] * len(routes), distances, reference)
        raw_ratios = [float(x) for x in bundle["model"].predict(features[bundle["features"]])]
        low, high = bundle.get("ratio_range") or (MIN_RATIO, MAX_RATIO)
        clamped = any(r <= low + 1e-9 or r >= high - 1e-9 for r in raw_ratios)
        out_of_domain = any(
            d < 1.0 or d > 15.0 or (d / ref * 60.0) < 8.0 or (d / ref * 60.0) > 65.0
            for d, ref in zip(distances, reference)
        )
        return {"ratio_clamped": clamped, "out_of_domain": out_of_domain, "is_peak": is_peak}
    except Exception:
        return {"ratio_clamped": False, "out_of_domain": False, "is_peak": is_peak}
