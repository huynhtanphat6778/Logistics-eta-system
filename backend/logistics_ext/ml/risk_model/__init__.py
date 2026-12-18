"""Cảnh báo trễ có xét độ bất định: hồi quy phân vị dự báo thời gian đến ở mức tin cậy cao.

Quy tắc cũ (hệ thống ETA): at_risk khi (giờ đến dự kiến) cách deadline < 5 phút, bất kể ETA ngắn hay dài.
Ở đây: at_risk khi giờ đến ở phân vị q (mặc định 0.85) vượt deadline. ETA dài/ít chắc chắn thì cảnh báo sớm hơn,
ETA ngắn/chắc chắn thì không báo nhầm. Mức `late` (ETA điểm đã vượt deadline) giữ nguyên như hệ thống cũ.

Chỉ bật khi đặt EXT_RISK_MODEL=1 VÀ có file model (huấn luyện bằng scripts/train_risk_model.py); thiếu một trong hai
thì dùng quy tắc cũ. Model huấn luyện trên GPS mô phỏng, cần huấn luyện lại bằng dữ liệu đo thật trước khi tin dùng.

audit 12/2026 (Phase ML-split, backend-architecture.md "ML: tách biệt mô hình, dữ liệu, tiền xử lý,
suy luận"): trước đây là 1 file duy nhất `ml/risk_model.py` (~78 dòng). Nay tách thành gói:
  - `data.py`          — vị trí file model đã huấn luyện + công tắc bật/tắt (EXT_RISK_MODEL).
  - `preprocessing.py` — danh sách đặc trưng (FEATURES) + cách dựng hàng đặc trưng.
  - `model.py`          — huấn luyện (train) + nạp có cache (load) model đã huấn luyện.
  - `inference.py`      — quyết định mức rủi ro lúc runtime (adjusted_level), dùng model đã nạp.
File `__init__.py` này là MẶT TIỀN TƯƠNG THÍCH NGƯỢC: mọi nơi gọi `from ...ml import risk_model`
rồi dùng `risk_model.enabled()/model_path()/train()/load()/adjusted_level()/FEATURES/_cache` (API
cũ, xem `services/tracking/service.py` và `tests_ext/test_risk_model.py`) vẫn hoạt động y hệt,
không phải sửa gì ở nơi gọi. Vì `tests_ext/test_risk_model.py` có `monkeypatch.setattr(risk_model,
"load", ...)` để giả lập model trong test, `load` phải là 1 tên ở ngay namespace của file này (chứ
không phải chỉ tồn tại trong `model.py`) — xem thêm ghi chú ở `inference.py` về cách
`adjusted_level()` tra cứu lại `load` qua gói này mỗi lần gọi để việc monkeypatch có tác dụng."""

from . import data as _data
from . import model as _model
from .inference import adjusted_level
from .preprocessing import BASE_FEATURES, FEATURES, GPS_HISTORY_FEATURES, gps_history_features

enabled = _data.enabled
model_path = _data.model_path
train = _model.train
load = _model.load
_cache = _model._cache  # cùng 1 dict - test gọi risk_model._cache.clear() phải ảnh hưởng tới model.py

__all__ = ["FEATURES", "BASE_FEATURES", "GPS_HISTORY_FEATURES", "gps_history_features", "enabled",
           "model_path", "train", "load", "adjusted_level", "_cache"]
