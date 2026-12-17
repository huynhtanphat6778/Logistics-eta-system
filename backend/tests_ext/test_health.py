"""audit 12/2026 (Phase monitoring): test cho /ext/api/health — health check thực chất (kiểm tra
DB, hàng đợi thông báo, model rủi ro trễ), khác /health gốc ở app/main.py vốn chỉ trả về chuỗi tĩnh."""

API = "/ext/api"


def test_health_ok_no_auth_required(client):
    r = client.get(f"{API}/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["checks"]["database"] == {"ok": True}
    assert body["checks"]["notification_queue"]["ok"] is True
    assert isinstance(body["checks"]["notification_queue"]["pending"], int)
    assert body["checks"]["risk_model"]["enabled"] is False  # EXT_RISK_MODEL không bật trong test
    assert body["uptime_seconds"] >= 0


def test_health_reports_db_failure_as_degraded_not_500(client, db, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("DB giả lập lỗi")

    monkeypatch.setattr(db, "one", boom)
    r = client.get(f"{API}/health")
    assert r.status_code == 503
    body = r.json()
    assert body["status"] == "degraded"
    assert body["checks"]["database"]["ok"] is False
    assert "DB giả lập lỗi" in body["checks"]["database"]["error"]
