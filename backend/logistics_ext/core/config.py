"""Hằng số cấu hình nghiệp vụ."""

import re

MAX_OPTIMIZE_STOPS = 5          # bộ tối ưu thứ tự của hệ thống ETA cũ chỉ hỗ trợ tối đa 5 điểm
USERNAME_RE = re.compile(r"^[a-z0-9_.-]{3,32}$")
MIN_PASSWORD_LEN = 8
