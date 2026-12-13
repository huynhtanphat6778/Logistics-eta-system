"""Tính năng 2: trích xuất lý do trễ + số phút trễ ước tính từ tin nhắn tự do của shipper.

Dùng Anthropic API khi có ANTHROPIC_API_KEY; nếu không có khoá, gói `anthropic` chưa cài,
hoặc lời gọi API lỗi/hết giờ, tự động rơi về luật heuristic (rule-based) để hệ thống luôn trả lời được.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

from ..core.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL

_KEYWORD_REASONS = [
    (re.compile(r"kẹt xe|tắc đường|ùn tắc", re.IGNORECASE), "Kẹt xe / ùn tắc giao thông"),
    (re.compile(r"tai nạn", re.IGNORECASE), "Tai nạn giao thông trên tuyến"),
    (re.compile(r"hỏng xe|xe hỏng|thủng lốp|hết xăng|hết điện", re.IGNORECASE), "Sự cố phương tiện"),
    (re.compile(r"chờ khách|khách chưa|khách không có mặt|khách vắng", re.IGNORECASE), "Chờ khách hàng tại điểm giao"),
    (re.compile(r"mưa|ngập|thời tiết|lũ", re.IGNORECASE), "Thời tiết xấu / ngập nước"),
    (re.compile(r"sai địa chỉ|nhầm địa chỉ|không tìm thấy địa chỉ", re.IGNORECASE), "Sai/khó xác định địa chỉ giao hàng"),
]

_MINUTES_RE = re.compile(r"(\d{1,3})\s*(?:phút|phut|p\b|min)", re.IGNORECASE)
_HOURS_RE = re.compile(r"(\d{1,2})\s*(?:tiếng|giờ|h\b|hour)", re.IGNORECASE)


def _rule_based_extract(message: str) -> Dict[str, Any]:
    reason = "Khác (không xác định được từ nội dung)"
    for pattern, label in _KEYWORD_REASONS:
        if pattern.search(message):
            reason = label
            break

    extra_minutes: Optional[float] = None
    m = _MINUTES_RE.search(message)
    h = _HOURS_RE.search(message)
    if h:
        extra_minutes = float(h.group(1)) * 60
        m2 = _MINUTES_RE.search(message[h.end():])
        if m2:
            extra_minutes += float(m2.group(1))
    elif m:
        extra_minutes = float(m.group(1))

    return {"reason": reason, "extra_minutes": extra_minutes, "source": "rule"}


def _ai_extract(message: str) -> Optional[Dict[str, Any]]:
    if not ANTHROPIC_API_KEY:
        return None
    try:
        import anthropic
    except ImportError:
        return None

    try:
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=200,
            system=(
                "Bạn trích xuất thông tin trễ giao hàng từ tin nhắn của shipper viết bằng tiếng Việt. "
                'Chỉ trả về JSON hợp lệ dạng {"reason": "<lý do ngắn gọn bằng tiếng Việt>", '
                '"extra_minutes": <số phút trễ ước tính, số hoặc null nếu không rõ>}. '
                "Không thêm chữ nào khác ngoài JSON."
            ),
            messages=[{"role": "user", "content": message}],
        )
        text = "".join(block.text for block in resp.content if getattr(block, "type", None) == "text").strip()
        data = json.loads(text)
        reason = str(data.get("reason") or "").strip()
        if not reason:
            return None
        extra_minutes = data.get("extra_minutes")
        extra_minutes = float(extra_minutes) if extra_minutes is not None else None
        return {"reason": reason, "extra_minutes": extra_minutes, "source": "ai"}
    except Exception:
        # Lỗi mạng, lỗi phân tích JSON, hết hạn mức, v.v. -> rơi về rule-based, không chặn luồng chính.
        return None


def extract_delay_info(message: str) -> Dict[str, Any]:
    message = (message or "").strip()
    if not message:
        return {"reason": "Không có nội dung", "extra_minutes": None, "source": "rule"}
    result = _ai_extract(message)
    if result is None:
        result = _rule_based_extract(message)
    return result
