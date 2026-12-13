from datetime import datetime, timedelta, timezone


def test_today_empty_when_no_extra_trips(client):
    r = client.get("/dispatch/api/today")
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["rows"] == []


def test_today_flags_overdue_stop(client, make_trip):
    past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
    make_trip(trip_id="TRIP_OVERDUE", stops=[
        {"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING", "deadline": past},
    ])
    r = client.get("/dispatch/api/today")
    assert r.status_code == 200, r.text
    rows = r.json()["rows"]
    assert any(row["trip_id"] == "TRIP_OVERDUE" and row["overdue_stops"] for row in rows)
    assert r.json()["trips_overdue"] >= 1


def test_today_flags_due_soon_stop(client, make_trip):
    soon = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    make_trip(trip_id="TRIP_SOON", stops=[
        {"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING", "deadline": soon},
    ])
    r = client.get("/dispatch/api/today")
    rows = r.json()["rows"]
    row = next(row for row in rows if row["trip_id"] == "TRIP_SOON")
    assert row["due_soon_stops"]
    assert not row["overdue_stops"]


def test_today_ignores_trip_without_deadline_or_silence(client, make_trip):
    make_trip(trip_id="TRIP_OK", stops=[
        {"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING"},
    ])
    r = client.get("/dispatch/api/today")
    rows = r.json()["rows"]
    assert all(row["trip_id"] != "TRIP_OK" for row in rows)


def test_today_flags_silent_trip(client, make_trip, monkeypatch):
    from app.services.trip_state_service import trip_state_service

    trip = make_trip(trip_id="TRIP_SILENT", status="IN_TRANSIT")
    stale = (datetime.now(timezone.utc) - timedelta(minutes=45)).isoformat()
    trip["last_timestamp"] = stale
    trip["status"] = "IN_TRANSIT"
    trip_state_service.save(trip)

    r = client.get("/dispatch/api/today")
    rows = r.json()["rows"]
    row = next(row for row in rows if row["trip_id"] == "TRIP_SILENT")
    assert row["silent_minutes"] is not None
    assert row["silent_minutes"] >= 44


def test_today_driver_role_filters_by_vehicle(client, make_trip):
    make_trip(trip_id="TRIP_A", vehicle_id="TRUCK_A", stops=[
        {"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING",
         "deadline": (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()},
    ])
    make_trip(trip_id="TRIP_B", vehicle_id="TRUCK_B", stops=[
        {"order_id": "O1", "lat": 10.77, "lng": 106.70, "status": "PENDING",
         "deadline": (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()},
    ])
    r = client.get("/dispatch/api/today", headers={"X-Role": "driver", "X-Vehicle-Id": "TRUCK_A"})
    assert r.status_code == 200, r.text
    rows = r.json()["rows"]
    assert all(row["vehicle_id"] == "TRUCK_A" for row in rows)
    assert any(row["trip_id"] == "TRIP_A" for row in rows)


def test_today_driver_role_without_vehicle_id_is_rejected(client):
    r = client.get("/dispatch/api/today", headers={"X-Role": "driver"})
    assert r.status_code == 400


def test_today_invalid_role_is_rejected(client):
    r = client.get("/dispatch/api/today", headers={"X-Role": "hacker"})
    assert r.status_code == 400
