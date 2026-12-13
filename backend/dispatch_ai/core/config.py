"""Hằng số cấu hình cho phần mở rộng AI điều phối (dispatch_ai).

Toàn bộ giá trị có thể ghi đè bằng biến môi trường để dễ kiểm thử / triển khai,
theo đúng quy ước đã dùng ở logistics_ext (EXT_*).
"""

from __future__ import annotations

import os

# Sau bao nhiêu phút không có điểm giao thì coi một chuyến IN_TRANSIT là "im lặng"
# (shipper có thể mất kết nối, hỏng xe, hoặc quên bật định vị).
SILENT_GPS_THRESHOLD_MIN = float(os.environ.get("DISPATCH_SILENT_MIN", "30"))

# Điểm giao có hạn (deadline) trong vòng bao nhiêu phút nữa thì xếp vào "sắp đến hạn".
DUE_SOON_THRESHOLD_MIN = float(os.environ.get("DISPATCH_DUE_SOON_MIN", "60"))

# Số ngày giữ bản ghi trong thùng rác trước khi coi là hết hạn (chỉ tính theo thời gian,
# việc xoá vĩnh viễn do người dùng chủ động gọi API purge).
TRASH_RETENTION_DAYS = int(os.environ.get("DISPATCH_TRASH_DAYS", "30"))

# Bật gọi Anthropic API để trích xuất lý do trễ / trả lời "Hỏi hệ thống".
# Khi trống hoặc không cài được gói `anthropic`, hệ thống tự dùng luật heuristic (rule-based).
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
ANTHROPIC_MODEL = os.environ.get("DISPATCH_ANTHROPIC_MODEL", "claude-haiku-4-5")

# Tên vai trò hợp lệ cho việc lọc dữ liệu (driver chỉ thấy xe của mình, các vai trò khác thấy tất cả).
ROLE_DRIVER = "driver"
ROLE_MANAGER = "manager"
VALID_ROLES = {ROLE_DRIVER, ROLE_MANAGER}
