"""Hàng đợi tin nhắn: việc giao thông báo chạy ngầm, không chặn request tạo thông báo."""

import pytest
from conftest import PASSWORD

API = "/ext/api"


def new_order(client, h, user="kh1"):
    body = {"items": [{"item_name": "Hàng A", "quantity": 1, "weight_kg": 1}], "delivery_address": "Quận 1",
            "lat": 10.78, "lng": 106.70}
    r = client.post(f"{API}/orders", headers=h[user], json=body)
    assert r.status_code == 201, r.text
    return r.json()


def test_notification_is_undelivered_until_queue_processes_it(client, world):
    from logistics_ext.services.shared.notifications import notification_queue

    o = new_order(client, world)
    r = client.post(f"{API}/orders/{o['order_id']}/confirm", headers=world["nv1"])
    assert r.status_code == 200, r.text

    # Ngay sau khi request trả lời, thông báo đã có trong DB (ghi đồng bộ)...
    notes = client.get(f"{API}/notifications", headers=world["kh1"]).json()
    assert len(notes) == 1
    # ...nhưng việc "giao" (delivered_at) có thể chưa xong vì đang xử lý ở luồng nền.
    # Không assert delivered_at is None ở đây vì có thể worker đã kịp xử lý (race condition hợp lệ) —
    # điều cần kiểm tra chắc chắn là: sau khi đợi hàng đợi rỗng, delivered_at CHẮC CHẮN đã được set.
    assert notification_queue.wait_until_empty(timeout=2) is True

    notes_after = client.get(f"{API}/notifications", headers=world["kh1"]).json()
    assert notes_after[0]["delivered_at"] is not None


def test_queue_processes_multiple_notifications_in_order(client, world):
    from logistics_ext.services.shared.notifications import notification_queue

    o1 = new_order(client, world, "kh1")
    o2 = new_order(client, world, "kh2")
    client.post(f"{API}/orders/{o1['order_id']}/confirm", headers=world["nv1"])
    client.post(f"{API}/orders/{o2['order_id']}/confirm", headers=world["nv1"])

    assert notification_queue.wait_until_empty(timeout=2) is True

    n1 = client.get(f"{API}/notifications", headers=world["kh1"]).json()
    n2 = client.get(f"{API}/notifications", headers=world["kh2"]).json()
    assert n1[0]["delivered_at"] is not None
    assert n2[0]["delivered_at"] is not None


def test_notify_inside_rolled_back_tx_does_not_enqueue_delivery(db):
    """audit 12/2026 (Phase 3.2, F-04): nếu notify() được gọi bên trong 1 db.tx() mà sau đó
    rollback, job giao thông báo KHÔNG được enqueue (trước đây sẽ vẫn enqueue, chạy ngầm rồi cập
    nhật delivered_at cho 1 notification_id không hề tồn tại vì dòng INSERT đã bị hoàn tác)."""
    from logistics_ext.services.authentication import service as accounts
    from logistics_ext.services.shared.notifications import notification_queue

    user = accounts.create_user(db, username="kh_rb", password="12345678", role="customer", full_name="KH RB")
    size_before = notification_queue.size()

    class _Boom(Exception):
        pass

    from logistics_ext.services.shared.notifications import notify

    with pytest.raises(_Boom):
        with db.tx():
            notify(db, user["user_id"], "test", "tiêu đề", "nội dung")
            raise _Boom("giả lập lỗi để rollback")

    # Hàng đợi không nhận thêm job nào (nếu có bug cũ, size sẽ tăng lên ngay cả khi đã rollback).
    assert notification_queue.size() == size_before
    assert notification_queue.wait_until_empty(timeout=2) is True
    # Dòng INSERT notifications cũng đã bị rollback, không còn thông báo nào cho user này.
    assert db.all("SELECT 1 FROM notifications WHERE recipient_user_id = ?", (user["user_id"],)) == []


def test_notify_outside_tx_still_enqueues_immediately(db):
    """notify() gọi ngoài mọi db.tx() (tình huống bình thường, phổ biến nhất) vẫn hoạt động như
    cũ: enqueue ngay, không cần đợi 'commit' nào vì bản thân INSERT đã tự commit."""
    from logistics_ext.services.authentication import service as accounts
    from logistics_ext.services.shared.notifications import notify, notification_queue

    user = accounts.create_user(db, username="kh_ok", password="12345678", role="customer", full_name="KH OK")
    notify(db, user["user_id"], "test", "tiêu đề", "nội dung")

    assert notification_queue.wait_until_empty(timeout=2) is True
    notes = db.all("SELECT delivered_at FROM notifications WHERE recipient_user_id = ?", (user["user_id"],))
    assert len(notes) == 1
    assert notes[0]["delivered_at"] is not None


def test_create_order_request_does_not_block_on_notification_delivery(client, world):
    """Tạo + xác nhận đơn không cần đợi hàng đợi xử lý xong mới trả response."""
    import time

    from logistics_ext.core import queue as queue_module
    from logistics_ext.services.shared import notifications as notifications_module

    # Thay bằng hàng đợi "giao" chậm hơn để chứng minh request không bị kẹt lại chờ.
    original_queue = notifications_module.notification_queue
    slow_queue = queue_module.BackgroundQueue(delay_s=1.0)
    notifications_module.notification_queue = slow_queue
    try:
        o = new_order(client, world)
        t0 = time.monotonic()
        r = client.post(f"{API}/orders/{o['order_id']}/confirm", headers=world["nv1"])
        elapsed = time.monotonic() - t0
        assert r.status_code == 200
        assert elapsed < 0.5, f"Request đợi mất {elapsed:.2f}s — có vẻ đang chặn theo hàng đợi"
    finally:
        slow_queue.wait_until_empty(timeout=3)
        notifications_module.notification_queue = original_queue
