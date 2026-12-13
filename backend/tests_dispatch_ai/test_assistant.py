from datetime import datetime, timedelta, timezone


def test_ask_about_silent_trips(client, make_trip):
    from app.services.trip_state_service import trip_state_service

    trip = make_trip(trip_id="TRIP_SILENT", status="IN_TRANSIT")
    trip["last_timestamp"] = (datetime.now(timezone.utc) - timedelta(minutes=50)).isoformat()
    trip_state_service.save(trip)

    r = client.post("/dispatch/api/ask", json={"question": "chuyến nào đang im lặng?"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert "TRIP_SILENT" in data["answer"]
    assert data["proposal_type"] == "none"
    assert data["status"] == "pending"


def test_ask_no_silent_trips_says_so(client):
    r = client.post("/dispatch/api/ask", json={"question": "có chuyến nào im lặng không?"})
    assert "không có chuyến nào" in r.json()["answer"].lower()


def test_ask_draft_message_creates_pending_proposal(client):
    r = client.post("/dispatch/api/ask", json={"question": "soạn tin nhắn cho khách chuyến TRIP_99"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["proposal_type"] == "draft_customer_message"
    assert data["status"] == "pending"
    assert data["payload_json"] is not None


def test_confirm_proposal_changes_status(client):
    created = client.post("/dispatch/api/ask", json={"question": "soạn tin nhắn cho khách chuyến TRIP_1"}).json()
    proposal_id = created["proposal_id"]

    confirmed = client.post(f"/dispatch/api/ask/{proposal_id}/confirm")
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()["status"] == "confirmed"

    # Không thể xác nhận lại lần hai
    again = client.post(f"/dispatch/api/ask/{proposal_id}/confirm")
    assert again.status_code == 409


def test_reject_proposal(client):
    created = client.post("/dispatch/api/ask", json={"question": "soạn tin nhắn cho khách chuyến TRIP_1"}).json()
    r = client.post(f"/dispatch/api/ask/{created['proposal_id']}/reject")
    assert r.status_code == 200
    assert r.json()["status"] == "rejected"


def test_confirm_proposal_with_no_action_is_rejected(client):
    created = client.post("/dispatch/api/ask", json={"question": "chuyến nào trễ hôm nay"}).json()
    r = client.post(f"/dispatch/api/ask/{created['proposal_id']}/confirm")
    assert r.status_code == 400


def test_confirm_unknown_proposal_404(client):
    r = client.post("/dispatch/api/ask/999999/confirm")
    assert r.status_code == 404


def test_ask_empty_question_rejected(client):
    r = client.post("/dispatch/api/ask", json={"question": "   "})
    assert r.status_code == 400
