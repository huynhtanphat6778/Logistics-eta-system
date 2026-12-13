"""Đăng ký, đăng nhập, người dùng, khách hàng, shipper."""

from fastapi import APIRouter, Depends, Request

from ..core.db import ExtDB
from ..core.ratelimit import login_limiter
from ..schemas.auth import CustomerUpdateIn, LoginIn, RegisterIn, StaffUserIn
from ..services import accounts
from .deps import STAFF, current_user, db_dep, guard, require

router = APIRouter()


@router.post("/auth/register", status_code=201, summary="Khách hàng tự đăng ký")
def register(body: RegisterIn, db: ExtDB = Depends(db_dep)):
    return guard(accounts.create_user, db, role="customer", **body.model_dump())


@router.post("/auth/login", summary="Đăng nhập, nhận token")
def login(body: LoginIn, request: Request, db: ExtDB = Depends(db_dep)):
    # Giới hạn theo (tài khoản, IP) chứ không phải theo IP nói chung: chặn dò mật khẩu nhắm vào
    # một tài khoản cụ thể, nhưng không chặn nhiều người dùng khác nhau cùng đăng nhập từ một
    # mạng chung (vd. văn phòng dùng chung NAT).
    client_ip = request.client.host if request.client else "unknown"
    login_limiter.check(f"login:{body.username.lower()}:{client_ip}")
    return guard(accounts.login, db, body.username, body.password)


@router.get("/auth/me", summary="Thông tin tài khoản hiện tại")
def me(user=Depends(current_user), db: ExtDB = Depends(db_dep)):
    return guard(accounts.public_user, db, user["user_id"])


@router.post("/users", status_code=201, summary="Admin tạo tài khoản nhân viên/shipper/admin")
def create_staff_user(body: StaffUserIn, user=Depends(require("admin")), db: ExtDB = Depends(db_dep)):
    return guard(accounts.create_user, db, **body.model_dump())


@router.get("/users", summary="Admin xem danh sách tài khoản")
def list_users(user=Depends(require("admin")), db: ExtDB = Depends(db_dep)):
    rows = db.all("SELECT user_id FROM users ORDER BY user_id")
    return [accounts.public_user(db, r["user_id"]) for r in rows]


@router.get("/customers", summary="Nhân viên xem danh sách khách hàng")
def list_customers(user=Depends(require(*STAFF)), db: ExtDB = Depends(db_dep)):
    rows = db.all("SELECT u.user_id FROM users u JOIN customers c ON c.user_id = u.user_id ORDER BY u.user_id")
    return [accounts.public_user(db, r["user_id"]) for r in rows]


@router.put("/customers/me", summary="Khách hàng cập nhật thông tin và địa chỉ mặc định")
def update_me(body: CustomerUpdateIn, user=Depends(require("customer")), db: ExtDB = Depends(db_dep)):
    return guard(accounts.update_customer, db, user["user_id"], **body.model_dump())


@router.get("/shippers", summary="Nhân viên xem danh sách shipper")
def list_shippers(user=Depends(require(*STAFF)), db: ExtDB = Depends(db_dep)):
    return db.all("SELECT s.shipper_id, s.vehicle_id, s.status, u.full_name, u.phone FROM shippers s "
                  "JOIN users u ON u.user_id = s.user_id WHERE u.is_active = 1 ORDER BY s.shipper_id")
