def test_create_report_rule_based(client):
    r = client.post("/dispatch/api/delay-reports", json={
        "trip_id": "TRIP_1", "vehicle_id": "TRUCK_A", "message": "em kẹt xe, trễ 20 phút",
    })
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["trip_id"] == "TRIP_1"
    assert data["extra_minutes"] == 20
    assert data["source"] == "rule"


def test_list_reports_filters_by_trip(client):
    client.post("/dispatch/api/delay-reports", json={"trip_id": "TRIP_1", "message": "kẹt xe"})
    client.post("/dispatch/api/delay-reports", json={"trip_id": "TRIP_2", "message": "tai nạn"})
    r = client.get("/dispatch/api/delay-reports", params={"trip_id": "TRIP_1"})
    rows = r.json()
    assert len(rows) == 1
    assert rows[0]["trip_id"] == "TRIP_1"


def test_list_reports_driver_role_filters_by_vehicle(client):
    client.post("/dispatch/api/delay-reports", json={"trip_id": "T1", "vehicle_id": "TRUCK_A", "message": "kẹt xe"})
    client.post("/dispatch/api/delay-reports", json={"trip_id": "T2", "vehicle_id": "TRUCK_B", "message": "kẹt xe"})
    r = client.get("/dispatch/api/delay-reports", headers={"X-Role": "driver", "X-Vehicle-Id": "TRUCK_A"})
    rows = r.json()
    assert all(row["vehicle_id"] == "TRUCK_A" for row in rows)


def test_soft_delete_moves_to_trash_and_can_restore(client):
    created = client.post("/dispatch/api/delay-reports", json={"trip_id": "T1", "message": "kẹt xe"}).json()
    report_id = created["report_id"]

    r = client.delete(f"/dispatch/api/delay-reports/{report_id}")
    assert r.status_code == 204

    remaining = client.get("/dispatch/api/delay-reports").json()
    assert all(row["report_id"] != report_id for row in remaining)

    trash = client.get("/dispatch/api/trash").json()
    trash_entry = next(t for t in trash if t["entity_id"] == report_id)

    restored = client.post(f"/dispatch/api/trash/{trash_entry['trash_id']}/restore")
    assert restored.status_code == 200, restored.text
    assert restored.json()["report_id"] == report_id

    remaining_after = client.get("/dispatch/api/delay-reports").json()
    assert any(row["report_id"] == report_id for row in remaining_after)


def test_delete_nonexistent_report_404(client):
    r = client.delete("/dispatch/api/delay-reports/99999")
    assert r.status_code == 404


def test_export_returns_file(client):
    client.post("/dispatch/api/delay-reports", json={"trip_id": "T1", "message": "kẹt xe, trễ 5 phút"})
    r = client.get("/dispatch/api/delay-reports/export")
    assert r.status_code == 200
    assert r.headers["content-type"] in (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "text/csv",
    )
    assert len(r.content) > 0
