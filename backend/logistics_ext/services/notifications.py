"""Thông báo: gửi theo quy tắc người nhận và truy vấn của người dùng."""

from typing import Any, Dict, List, Optional

from ..core.db import ExtDB, now_iso
from ..core.errors import ExtError


def notify(db: ExtDB, user_id: int, ntype: str, title: str, message: str, order_id: Optional[int] = None) -> None:
    db.execute(
        "INSERT INTO notifications(recipient_user_id, type, title, message, order_id, created_at) VALUES (?,?,?,?,?,?)",
        (user_id, ntype, title, message, order_id, now_iso()),
    )


def notify_staff(db: ExtDB, ntype: str, title: str, message: str, order_id: Optional[int] = None) -> None:
    for row in db.all(
        "SELECT u.user_id FROM users u JOIN roles r ON r.role_id = u.role_id "
        "WHERE r.role_name IN ('admin','staff') AND u.is_active = 1"
    ):
        notify(db, row["user_id"], ntype, title, message, order_id)


def order_customer_user(db: ExtDB, order_id: int) -> int:
    row = db.one(
        "SELECT c.user_id FROM orders o JOIN customers c ON c.customer_id = o.customer_id WHERE o.order_id = ?",
        (order_id,),
    )
    return row["user_id"]


def order_code(db: ExtDB, order_id: int) -> str:
    return db.one("SELECT order_code FROM orders WHERE order_id = ?", (order_id,))["order_code"]


def list_notifications(db: ExtDB, user_id: int, unread_only: bool) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM notifications WHERE recipient_user_id = ?"
    if unread_only:
        sql += " AND is_read = 0"
    rows = db.all(sql + " ORDER BY notification_id DESC LIMIT 200", (user_id,))
    for r in rows:
        r["is_read"] = bool(r["is_read"])
    return rows


def mark_read(db: ExtDB, user_id: int, notification_id: Optional[int]) -> int:
    with db.tx():
        if notification_id is None:
            cur = db.execute("UPDATE notifications SET is_read = 1 WHERE recipient_user_id = ? AND is_read = 0", (user_id,))
        else:
            cur = db.execute("UPDATE notifications SET is_read = 1 WHERE recipient_user_id = ? AND notification_id = ?",
                             (user_id, notification_id))
            if cur.rowcount == 0:
                raise ExtError(404, "Không tìm thấy thông báo")
    return cur.rowcount
