def test_mcp_resources_list(client):
    r = client.get("/dispatch/api/mcp/resources")
    assert r.status_code == 200
    assert r.json()["resources"][0]["uri"] == "dispatch-ai://today-summary"


def test_mcp_resources_today_returns_json_text(client):
    r = client.get("/dispatch/api/mcp/resources/today")
    assert r.status_code == 200
    body = r.json()
    assert body["mimeType"] == "application/json"
    assert "total_trips" in body["text"]


def test_composed_app_still_serves_original_api(client):
    """dispatch_ai.main.app phải gồm cả hệ thống ETA gốc, không bị che mất."""
    r = client.get("/api/v1/trips")
    assert r.status_code == 200


def test_composed_app_still_serves_ext_ui(client):
    r = client.get("/ext/")
    assert r.status_code == 200


def test_dispatch_web_ui_served(client):
    r = client.get("/dispatch/")
    assert r.status_code == 200
    assert "Điều phối AI" in r.text or "text/html" in r.headers.get("content-type", "")
