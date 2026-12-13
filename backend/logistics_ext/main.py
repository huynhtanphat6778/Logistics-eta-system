"""Điểm vào mở rộng: nạp ứng dụng ETA có sẵn (không sửa) rồi gắn thêm API và giao diện /ext.

Chạy:  cd backend && uvicorn logistics_ext.main:app --port 8000
Tài khoản admin đầu tiên: đặt EXT_ADMIN_USER và EXT_ADMIN_PASSWORD trước khi chạy (không có mật khẩu mặc định).
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.main import app  # ứng dụng ETA gốc, giữ nguyên

from .api import router
from .core.db import get_db
from .core.errors import ExtError
from .services import accounts

logger = logging.getLogger("logistics_ext")


def bootstrap_admin() -> None:
    user, pwd = os.environ.get("EXT_ADMIN_USER", "").strip(), os.environ.get("EXT_ADMIN_PASSWORD", "")
    if not user or not pwd:
        return
    db = get_db()
    if db.one("SELECT 1 FROM users WHERE username = ?", (user.lower(),)):
        return
    accounts.create_user(db, username=user, password=pwd, role="admin", full_name="Quản trị hệ thống")
    logger.info("Đã tạo tài khoản admin '%s'", user)


@app.exception_handler(ExtError)
async def _ext_error(request: Request, exc: ExtError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.detail})


app.include_router(router)  # phải gắn trước mount tĩnh để /ext/api/* không bị mount che
app.mount("/ext", StaticFiles(directory=str(Path(__file__).parent / "web"), html=True), name="ext-ui")
bootstrap_admin()
