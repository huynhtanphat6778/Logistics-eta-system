"""Tính năng 3: "Hỏi hệ thống" — trợ lý hỏi đáp, chỉ ĐỀ XUẤT hành động, không tự ghi dữ liệu.

Mẫu propose-then-confirm (tham khảo "Hỏi CRM" của crm-naai): mọi câu hỏi đều trả lời ngay (đọc
dữ liệu "Hôm nay" + báo cáo trễ), và nếu câu hỏi ngụ ý một hành động ghi dữ liệu (vd. soạn tin
nhắn cho khách), hệ thống chỉ tạo một "đề xuất" ở trạng thái pending. Đề xuất đó CHỈ được ghi
nhận chính thức khi gọi API confirm riêng — không có bước ghi nào xảy ra ngầm.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional

from ..core.config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL
from ..core.db import Db, now_iso
from ..core.errors import DispatchError
from . import today as today_service

_DRAFT_MESSAGE_RE = re.compile(r"soạn tin|nhắn tin|viết tin nhắn|thông báo cho khách", re.IGNORECASE)
_TRIP_ID_RE = re.compile(r"\b([A-Za-z0-9_.-]{3,64})\b")


def _rule_based_answer(question: str, summary: Dict[str, Any]) -> Dict[str, Any]:
    q = question.lower()
    if "im lặng" in q or "mất tín hiệu" in q or "mất kết nối" in q:
        rows = [r for r in summary["rows"] if r["silent_minutes"] is not None]
        if not rows:
            return {"answer": "Hiện không có chuyến nào bị mất tín hiệu GPS quá ngưỡng.", "proposal": None}
        lines = [f"- {r['trip_id']} (xe {r['vehicle_id']}): im lặng {r['silent_minutes']} phút" for r in rows]
        return {"answer": "Các chuyến đang im lặng:\n" + "\n".join(lines), "proposal": None}

    if "trễ" in q or "quá hạn" in q:
        rows = [r for r in summary["rows"] if r["overdue_stops"]]
        if not rows:
            return {"answer": "Hiện không có chuyến nào quá hạn giao.", "proposal": None}
        lines = [f"- {r['trip_id']} (xe {r['vehicle_id']}): {len(r['overdue_stops'])} điểm quá hạn" for r in rows]
        return {"answer": "Các chuyến có điểm quá hạn:\n" + "\n".join(lines), "proposal": None}

    if _DRAFT_MESSAGE_RE.search(question):
        match = _TRIP_ID_RE.search(question.replace("soạn tin", "").replace("tin nhắn", ""))
        trip_id = match.group(1) if match else None
        draft = (
            f"Kính gửi Quý khách, đơn hàng thuộc chuyến {trip_id or '(chưa rõ)'} đang gặp sự cố giao thông "
            "và có thể đến trễ hơn dự kiến. Chúng tôi xin lỗi vì sự bất tiện này và sẽ cập nhật sớm nhất."
        )
        return {
            "answer": f"Đã soạn nháp tin nhắn cho khách hàng (chuyến {trip_id or 'chưa rõ'}). "
                      "Cần xác nhận (confirm) trước khi coi là chính thức.",
            "proposal": {"type": "draft_customer_message", "trip_id": trip_id, "message": draft},
        }

    return {
        "answer": "Mình chưa hiểu rõ câu hỏi. Thử hỏi: 'chuyến nào trễ hôm nay', "
                  "'chuyến nào đang im lặng', hoặc 'soạn tin nhắn cho khách chuyến TRIP_123'.",
        "proposal": None,
    }


def _ai_answer(question: str, summary: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if not ANTHROPIC_API_KEY:
        return None
    try:
        import anthropic
    except ImportError:
        return None
    try:
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        context = json.dumps(summary, ensure_ascii=False)[:4000]
        resp = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=500,
            system=(
                "Bạn là trợ lý điều phối logistics. Dưới đây là dữ liệu 'Hôm nay' (JSON) của hệ thống: "
                f"{context}\n"
                'Trả lời câu hỏi của điều phối viên bằng JSON: {"answer": "<câu trả lời tiếng Việt, '
                'CHỈ dựa trên dữ liệu trên, không bịa số liệu>", "proposal": null} . '
                "Nếu câu hỏi yêu cầu soạn tin nhắn cho khách hàng, đặt proposal là "
                '{"type": "draft_customer_message", "trip_id": "<mã chuyến nếu có>", "message": "<nội dung>"}. '
                "Không tự ý thực hiện hành động nào khác ngoài đề xuất. Chỉ trả JSON, không thêm chữ khác."
            ),
            messages=[{"role": "user", "content": question}],
        )
        text = "".join(block.text for block in resp.content if getattr(block, "type", None) == "text").strip()
        data = json.loads(text)
        return {"answer": str(data.get("answer") or "").strip() or "(không có câu trả lời)",
                "proposal": data.get("proposal")}
    except Exception:
        return None


def ask(db: Db, question: str) -> Dict[str, Any]:
    question = (question or "").strip()
    if not question:
        raise DispatchError(400, "Câu hỏi không được để trống")

    summary = today_service.build_today_summary()
    result = _ai_answer(question, summary) or _rule_based_answer(question, summary)
    proposal = result.get("proposal")

    proposal_type = proposal["type"] if proposal else "none"
    proposal_id = db.execute(
        "INSERT INTO assistant_proposals (question, proposal_type, answer, payload_json, status, created_at) "
        "VALUES (?, ?, ?, ?, 'pending', ?)",
        (question, proposal_type, result["answer"], json.dumps(proposal) if proposal else None, now_iso()),
    )
    row = db.one("SELECT * FROM assistant_proposals WHERE proposal_id = ?", (proposal_id,))
    return row


def confirm_proposal(db: Db, proposal_id: int) -> Dict[str, Any]:
    row = db.one("SELECT * FROM assistant_proposals WHERE proposal_id = ?", (proposal_id,))
    if not row:
        raise DispatchError(404, f"Không tìm thấy đề xuất có ID: {proposal_id}")
    if row["status"] != "pending":
        raise DispatchError(409, f"Đề xuất {proposal_id} đã ở trạng thái '{row['status']}', không thể xác nhận lại")
    if row["proposal_type"] == "none":
        raise DispatchError(400, f"Đề xuất {proposal_id} không có hành động nào cần xác nhận")
    db.execute(
        "UPDATE assistant_proposals SET status = 'confirmed', resolved_at = ? WHERE proposal_id = ?",
        (now_iso(), proposal_id),
    )
    return db.one("SELECT * FROM assistant_proposals WHERE proposal_id = ?", (proposal_id,))


def reject_proposal(db: Db, proposal_id: int) -> Dict[str, Any]:
    row = db.one("SELECT * FROM assistant_proposals WHERE proposal_id = ?", (proposal_id,))
    if not row:
        raise DispatchError(404, f"Không tìm thấy đề xuất có ID: {proposal_id}")
    if row["status"] != "pending":
        raise DispatchError(409, f"Đề xuất {proposal_id} đã ở trạng thái '{row['status']}'")
    db.execute(
        "UPDATE assistant_proposals SET status = 'rejected', resolved_at = ? WHERE proposal_id = ?",
        (now_iso(), proposal_id),
    )
    return db.one("SELECT * FROM assistant_proposals WHERE proposal_id = ?", (proposal_id,))
