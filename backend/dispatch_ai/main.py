"""Điểm vào của phần mở rộng "AI điều phối": nạp ứng dụng gốc + logistics_ext (không sửa)
rồi gắn thêm API và giao diện /dispatch.

Chạy (đã có đủ cả ETA gốc, quản lý giao hàng nhiều điểm, và AI điều phối):
  cd backend && uvicorn dispatch_ai.main:app --port 8000

Chỉ muốn ETA gốc: uvicorn app.main:app
Chỉ muốn thêm quản lý giao hàng (không AI điều phối): uvicorn logistics_ext.main:app
"""

from __future__ import annotations

from pathlib import Path

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from logistics_ext.main import app  # ứng dụng gốc + /ext, giữ nguyên

from .api import router
from .core.errors import DispatchError


@app.exception_handler(DispatchError)
async def _dispatch_error(request: Request, exc: DispatchError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.detail})


app.include_router(router)  # phải gắn trước mount tĩnh để /dispatch/api/* không bị mount che
app.mount("/dispatch", StaticFiles(directory=str(Path(__file__).parent / "web"), html=True), name="dispatch-ui")
