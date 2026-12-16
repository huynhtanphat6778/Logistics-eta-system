"""Hằng số cấu hình nghiệp vụ."""

import os
import re

MAX_OPTIMIZE_STOPS = 5          # bộ tối ưu thứ tự của hệ thống ETA cũ chỉ hỗ trợ tối đa 5 điểm
USERNAME_RE = re.compile(r"^[a-z0-9_.-]{3,32}$")
MIN_PASSWORD_LEN = 8

# Nối delay_risk_detector + multistop_optimizer.replan (backend/src) vào luồng GPS thật (xem
# logistics_ext/services/reopt.py). Giá trị MINH HOẠ, có thể chỉnh qua biến môi trường.
REOPT_AT_RISK_BUFFER_S = float(os.environ.get("EXT_REOPT_AT_RISK_BUFFER_S", "600"))
REOPT_MIN_INTERVAL_S = float(os.environ.get("EXT_REOPT_MIN_INTERVAL_S", "300"))
REOPT_MIN_IMPROVEMENT_S = float(os.environ.get("EXT_REOPT_MIN_IMPROVEMENT_S", "60"))
