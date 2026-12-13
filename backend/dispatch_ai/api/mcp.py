"""Khung (scaffold) tài nguyên chỉ-đọc theo hướng MCP (Model Context Protocol).

Đây KHÔNG phải một MCP server đầy đủ (stdio/SSE transport) — để tránh thêm một tiến trình/
phụ thuộc runtime mới vào đồ án, phần này phơi ra đúng dữ liệu mà một MCP resource sẽ cần,
dưới dạng JSON REST chỉ-đọc, theo hình dạng {uri, name, mimeType, text}. Khi cần một MCP server
thật, có thể bọc các hàm bên dưới bằng gói `mcp` (ví dụ FastMCP) mà không phải sửa lại nghiệp vụ.
"""

from __future__ import annotations

import json

from fastapi import APIRouter

from ..services import today as today_service

router = APIRouter(tags=["Điều phối: MCP (chỉ đọc, khung sườn)"])

RESOURCE_URI = "dispatch-ai://today-summary"


@router.get("/mcp/resources", summary="Danh sách tài nguyên MCP chỉ-đọc khả dụng")
def list_resources():
    return {
        "resources": [
            {
                "uri": RESOURCE_URI,
                "name": "Bảng Hôm nay (quá hạn / sắp đến hạn / im lặng)",
                "mimeType": "application/json",
            }
        ]
    }


@router.get("/mcp/resources/today", summary="Đọc tài nguyên MCP: bảng Hôm nay")
def read_today_resource():
    summary = today_service.build_today_summary()
    return {
        "uri": RESOURCE_URI,
        "name": "today-summary",
        "mimeType": "application/json",
        "text": json.dumps(summary, ensure_ascii=False),
    }
