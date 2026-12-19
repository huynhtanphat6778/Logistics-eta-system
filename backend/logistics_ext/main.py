"""Điểm vào mở rộng: nạp ứng dụng ETA có sẵn (không sửa) rồi gắn thêm API và giao diện /ext.

Chạy:  cd backend && uvicorn logistics_ext.main:app --port 8000
Tài khoản admin đầu tiên: đặt EXT_ADMIN_USER và EXT_ADMIN_PASSWORD trước khi chạy (không có mật khẩu mặc định).
Tài khoản staff đầu tiên: đặt EXT_STAFF_USER và EXT_STAFF_PASSWORD trước khi chạy (không có mặc định).
Tài khoản demo (nút "Vào nhanh" ở frontend/ gốc): đặt EXT_BOOTSTRAP_DEMO=1 trước khi chạy (mặc định KHÔNG tạo).
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware import Middleware
from starlette.concurrency import run_in_threadpool
from starlette.middleware.base import BaseHTTPMiddleware

from app.main import app  # ứng dụng ETA gốc, giữ nguyên

from .api import router
from .api.deps import current_user
from .core.db import get_db
from .core.errors import ExtError
from .services.authentication import service as accounts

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


def bootstrap_staff() -> None:
    """Giống bootstrap_admin: tạo 1 tài khoản "staff" (nhân viên điều phối — xem đơn hàng,
    duyệt/từ chối shipper tự đăng ký) nếu đặt EXT_STAFF_USER/EXT_STAFF_PASSWORD trước khi chạy.
    Không có mặc định: role này đủ quyền để không nên tự bật khi không được yêu cầu rõ ràng."""
    user, pwd = os.environ.get("EXT_STAFF_USER", "").strip(), os.environ.get("EXT_STAFF_PASSWORD", "")
    if not user or not pwd:
        return
    db = get_db()
    if db.one("SELECT 1 FROM users WHERE username = ?", (user.lower(),)):
        return
    accounts.create_user(db, username=user, password=pwd, role="staff", full_name="Nhân viên điều phối")
    logger.info("Đã tạo tài khoản staff '%s'", user)


DEMO_USERNAME = "demo"
DEMO_PASSWORD = "demo12345"


def bootstrap_demo_customer() -> None:
    """Tài khoản demo cho nút "Vào nhanh" ở trang đăng nhập (frontend/ gốc, AuthPage.jsx) — role
    customer (quyền thấp nhất), thông tin không bí mật, chỉ để thử nhanh giao diện mà không cần tự
    đăng ký trước.

    audit 12/2026: trước đây LUÔN tạo (không điều kiện) — đổi thành tùy chọn, giống bootstrap_admin/
    bootstrap_staff ở trên, theo yêu cầu có một môi trường "sạch" chỉ có đúng các tài khoản được
    tạo rõ ràng. Đặt EXT_BOOTSTRAP_DEMO=1 trước khi chạy nếu muốn bật lại (vd. để nút "Vào nhanh"
    hoạt động) — mặc định giờ KHÔNG tạo."""
    if os.environ.get("EXT_BOOTSTRAP_DEMO", "").strip().lower() not in ("1", "true", "yes"):
        return
    db = get_db()
    if db.one("SELECT 1 FROM users WHERE username = ?", (DEMO_USERNAME,)):
        return
    accounts.create_user(db, username=DEMO_USERNAME, password=DEMO_PASSWORD, role="customer", full_name="Tài khoản Demo")


def log_accounts_status(db=None) -> None:
    """AUD-005: ghi đường dẫn CSDL tài khoản đang dùng; cảnh báo khi 0 tài khoản (vd. DB mới/rỗng do
    đổi EXT_DB_PATH hoặc chạy từ thư mục khác) để lỗi "mất tài khoản" lộ ra ngay lúc khởi động."""
    db = db or get_db()
    path = db.path if db.path == ":memory:" else str(Path(db.path).resolve())
    n = db.one("SELECT COUNT(*) AS n FROM users")["n"]
    logger.info("CSDL tài khoản: %s (%d tài khoản)", path, n)
    if n == 0:
        logger.warning(
            "CSDL tài khoản %s chưa có tài khoản nào. Nếu trước đây đã có, kiểm tra EXT_DB_PATH/thư mục chạy. "
            "Để tạo admin đầu tiên, đặt EXT_ADMIN_USER và EXT_ADMIN_PASSWORD rồi khởi động lại.", path)


@app.exception_handler(ExtError)
async def _ext_error(request: Request, exc: ExtError):
    return JSONResponse(status_code=exc.status, content={"detail": exc.detail})


_V1_WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
_V1_TRIP_PATH = re.compile(r"^/api/v1/trips/([^/]+)(?:/reset)?/?$")


async def _v1_write_guard(request: Request, call_next):
    """AUD-006: route ghi của /api/v1 (app gốc, không có auth) phải kèm token /ext hợp lệ (mọi vai trò);
    đọc vẫn mở. AUD-017: chuyến do /ext quản lý (routes.trip_id) chỉ được ghi qua /ext/api."""
    path = request.url.path
    if request.method not in _V1_WRITE_METHODS or not (path == "/api/v1" or path.startswith("/api/v1/")):
        return await call_next(request)
    try:
        # SQLite đồng bộ (ExtDB._lock có thể bị giữ lâu khi gọi OSRM): không chạy trên event loop
        await run_in_threadpool(current_user, request.headers.get("authorization"), get_db())
    except HTTPException as exc:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    trip_id = None
    m = _V1_TRIP_PATH.match(path)
    if m:
        trip_id = m.group(1)
    elif path.rstrip("/") == "/api/v1/gps/ingest":
        try:
            trip_id = json.loads(await request.body()).get("trip_id")
        except (ValueError, AttributeError):
            pass  # body hỏng: để app gốc trả 422 như cũ
    if isinstance(trip_id, str) and await run_in_threadpool(
            get_db().one, "SELECT 1 FROM routes WHERE trip_id = ?", (trip_id.strip(),)):
        return JSONResponse(status_code=409, content={
            "detail": "Chuyến do hệ thống điều phối quản lý, dùng /ext/api"})
    return await call_next(request)


# Thêm vào CUỐI danh sách (lớp trong cùng, sau CORS) để phản hồi 401/409 vẫn mang header CORS.
app.user_middleware.append(Middleware(BaseHTTPMiddleware, dispatch=_v1_write_guard))
app.middleware_stack = None  # buộc dựng lại ngăn xếp middleware nếu đã dựng

app.include_router(router)  # phải gắn trước mount tĩnh để /ext/api/* không bị mount che
app.mount("/ext", StaticFiles(directory=str(Path(__file__).parent / "web"), html=True), name="ext-ui")
bootstrap_admin()
bootstrap_staff()
bootstrap_demo_customer()
log_accounts_status()


# ==========================================
# PHỤC VỤ FRONTEND ĐÃ BUILD (chạy 1 local thay vì 2)
# Sau khi `npm run build` ở frontend/, bật lại backend (uvicorn logistics_ext.main:app)
# là đủ: http://127.0.0.1:8000 vừa có giao diện chính vừa có API /api/v1/* và /ext/*.
# Mount này PHẢI ở cuối cùng (sau /api/v1/*, /ext/*) vì StaticFiles(html=True) ở "/"
# là catch-all — gắn trước sẽ che mất các route phía trên. Nếu chưa build (frontend/dist
# chưa tồn tại, ví dụ đang code frontend với `npm run dev` để có hot-reload), backend bỏ
# qua bước này và chỉ phục vụ API như trước.
# ==========================================

_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
