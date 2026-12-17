"""Vị trí lưu model đã huấn luyện + công tắc bật/tắt (domain `data` của gói `risk_model`).

audit 12/2026 (Phase ML-split): tách từ `ml/risk_model.py` cũ — phần này không xử lý dữ liệu huấn
luyện (repo chưa có dataset/script huấn luyện thật, chỉ có tài liệu nhắc tới
`scripts/train_risk_model.py` chưa tồn tại), mà là nơi quyết định *lấy artifact model đã huấn
luyện từ đâu* và *có dùng model hay không* — vẫn là mối quan tâm "data" đúng nghĩa cấu hình nguồn
dữ liệu đầu vào cho suy luận (inference), khác với logic huấn luyện (`model.py`) hay tiền xử lý
đặc trưng (`preprocessing.py`)."""

import os
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "risk_model.joblib"


def enabled() -> bool:
    return os.environ.get("EXT_RISK_MODEL", "0") == "1"


def model_path() -> Path:
    return Path(os.environ.get("EXT_RISK_MODEL_PATH", str(DEFAULT_PATH)))
