"""Đăng ký, đăng nhập, token và hồ sơ khách hàng (domain `authentication`).

audit 12/2026 (Phase 4, backend-architecture.md mục 2): tách ra từ `services/accounts.py` cũ —
nửa "đăng nhập/token/khách hàng" ở lại đây; nửa "hồ sơ shipper" (duyệt, khoá, workload...) chuyển
sang `services/fleet_management/shipper_profile_service.py` vì phục vụ domain khác
(`fleet_management`, không phải `authentication`). `public_user()` ở lại đây vì được dùng bởi cả
2 domain — `fleet_management` import lại từ đây thay vì định nghĩa riêng, tránh trùng lặp."""

from typing import Any, Dict, List, Optional

from ...core import security
from ...core.config import MIN_PASSWORD_LEN, USERNAME_RE
from ...core.db import ExtDB, now_iso
from ...core.errors import ExtError


def create_user(db: ExtDB, *, username: str, password: str, role: str, full_name: str,
                phone: Optional[str] = None, vehicle_id: Optional[str] = None,
                address: Optional[str] = None, lat: Optional[float] = None, lng: Optional[float] = None,
                is_active: bool = True) -> Dict[str, Any]:
    username = username.strip().lower()
    if not USERNAME_RE.fullmatch(username):
        raise ExtError(422, "Tên đăng nhập 3-32 ký tự gồm chữ thường, số, '_', '.', '-'")
    if len(password) < MIN_PASSWORD_LEN:
        raise ExtError(422, f"Mật khẩu tối thiểu {MIN_PASSWORD_LEN} ký tự")
    if role == "shipper" and not (vehicle_id or "").strip():
        raise ExtError(422, "Shipper cần có mã xe (vehicle_id)")
    with db.tx():
        if db.one("SELECT 1 FROM users WHERE username = ?", (username,)):
            raise ExtError(409, "Tên đăng nhập đã tồn tại")
        role_row = db.one("SELECT role_id FROM roles WHERE role_name = ?", (role,))
        cur = db.execute(
            "INSERT INTO users(username, password_hash, role_id, full_name, phone, is_active, created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (username, security.hash_password(password), role_row["role_id"], full_name.strip(), phone,
             1 if is_active else 0, now_iso()),
        )
        uid = cur.lastrowid
        if role == "customer":
            db.execute("INSERT INTO customers(user_id, address, lat, lng) VALUES (?,?,?,?)", (uid, address, lat, lng))
        elif role == "shipper":
            db.execute("INSERT INTO shippers(user_id, vehicle_id) VALUES (?,?)", (uid, vehicle_id.strip()))
    return public_user(db, uid)


def public_user(db: ExtDB, user_id: int) -> Dict[str, Any]:
    u = db.one(
        "SELECT u.user_id, u.username, u.full_name, u.phone, u.is_active, r.role_name AS role "
        "FROM users u JOIN roles r ON r.role_id = u.role_id WHERE u.user_id = ?", (user_id,))
    if not u:
        raise ExtError(404, "Không tìm thấy người dùng")
    u["is_active"] = bool(u["is_active"])
    if u["role"] == "customer":
        u["customer"] = db.one("SELECT customer_id, address, lat, lng FROM customers WHERE user_id = ?", (user_id,))
    if u["role"] == "shipper":
        u["shipper"] = db.one("SELECT shipper_id, vehicle_id, status FROM shippers WHERE user_id = ?", (user_id,))
    return u


def login(db: ExtDB, username: str, password: str) -> Dict[str, Any]:
    row = db.one(
        "SELECT u.user_id, u.password_hash, u.is_active, r.role_name AS role FROM users u "
        "JOIN roles r ON r.role_id = u.role_id WHERE u.username = ?", (username.strip().lower(),))
    # Cùng một thông báo cho sai tên và sai mật khẩu (không lộ tài khoản có tồn tại hay không)
    if not row or not security.verify_password(password, row["password_hash"]):
        raise ExtError(401, "Sai tên đăng nhập hoặc mật khẩu")
    if not row["is_active"]:
        # Khác thông báo trên: người này đã gõ đúng mật khẩu nên không lộ gì thêm khi nói rõ lý do
        # (hiện chỉ xảy ra với shipper tự đăng ký đang chờ duyệt; tài khoản bị khoá cũng rơi vào đây).
        raise ExtError(403, "Tài khoản đang chờ nhân viên duyệt hoặc đã bị khoá.")
    return {"token": security.create_token(row["user_id"], row["role"]), "role": row["role"],
            "user": public_user(db, row["user_id"])}


def update_customer(db: ExtDB, user_id: int, *, full_name=None, phone=None, address=None, lat=None, lng=None):
    with db.tx():
        if full_name is not None or phone is not None:
            db.execute("UPDATE users SET full_name = COALESCE(?, full_name), phone = COALESCE(?, phone) WHERE user_id = ?",
                       (full_name, phone, user_id))
        db.execute("UPDATE customers SET address = COALESCE(?, address), lat = COALESCE(?, lat), lng = COALESCE(?, lng) "
                   "WHERE user_id = ?", (address, lat, lng, user_id))
    return public_user(db, user_id)


# audit 12/2026 (Phase 3.1, F-03): 2 hàm dưới đây chuyển từ api/auth.py (chạy thẳng db.all(...) ở
# router) vào đây, đúng quy ước tầng "api/ không viết SQL, chỉ gọi 1 service". Không đổi hành vi —
# chỉ đổi nơi chứa câu SQL. (list_shippers ở lại fleet_management/shipper_profile_service.py vì
# là truy vấn riêng cho domain shipper, xem file đó.)
def list_all_users(db: ExtDB) -> List[Dict[str, Any]]:
    rows = db.all("SELECT user_id FROM users ORDER BY user_id")
    return [public_user(db, r["user_id"]) for r in rows]


def list_customers(db: ExtDB) -> List[Dict[str, Any]]:
    rows = db.all("SELECT u.user_id FROM users u JOIN customers c ON c.user_id = u.user_id ORDER BY u.user_id")
    return [public_user(db, r["user_id"]) for r in rows]
