import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend" / "tests_ext"))
from test_ext_flow import API, DEPOT, iso, new_order, confirmed, shipper_id, make_route, notes  # noqa
from conftest import PASSWORD, _login

def test_p1_breakdown_deadend(client, world):
    sid = shipper_id(client, world, 0)
    veh = client.post(f"{API}/vehicles", headers=world["nv1"], json={"plate_number": "59X1-1", "vehicle_type": "VAN", "capacity_kg": 500}).json()
    client.post(f"{API}/vehicles/{veh['vehicle_id']}/assign", headers=world["nv1"], json={"shipper_id": sid})
    a = confirmed(client, world, lat=10.771, lng=106.701)
    b = confirmed(client, world, user="kh2", lat=10.790, lng=106.72)
    rid = make_route(client, world, [a, b])["route_id"]
    client.post(f"{API}/routes/{rid}/start", headers=world["ship1"])
    r = client.post(f"{API}/routes/{rid}/exceptions", headers=world["ship1"], json={"category": "VEHICLE_BREAKDOWN"})
    print("breakdown", r.status_code)
    print("vehicle", client.get(f"{API}/vehicles/{veh['vehicle_id']}", headers=world["nv1"]).json()["status"])
    print("order b", client.get(f"{API}/orders/{b['order_id']}", headers=world["nv1"]).json()["status"])
    # staff tries: cancel, re-route to ship2
    print("cancel b", client.post(f"{API}/orders/{b['order_id']}/cancel", headers=world["nv1"], json={}).status_code)
    print("reroute b->ship2", client.post(f"{API}/routes", headers=world["nv1"], json={"shipper_id": shipper_id(client, world, 1), "order_ids": [b["order_id"]], "depot": DEPOT}).status_code)
    print("add to route", client.post(f"{API}/routes/{rid}/orders", headers=world["nv1"], json={"order_id": b["order_id"]}).status_code)
    # shipper fails remaining -> route completes; vehicle stays MAINTENANCE; shipper available again; new route w/ broken vehicle?
    for o in (a, b):
        client.post(f"{API}/routes/{rid}/orders/{o['order_id']}/fail", headers=world["ship1"], json={"reason": "xe hỏng"})
    print("route", client.get(f"{API}/routes/{rid}", headers=world["nv1"]).json()["status"])
    print("order b after fail", client.get(f"{API}/orders/{b['order_id']}", headers=world["nv1"]).json()["status"])
    c = confirmed(client, world)
    r = client.post(f"{API}/routes", headers=world["nv1"], json={"shipper_id": sid, "order_ids": [c["order_id"]], "depot": DEPOT, "optimize": False})
    print("new route with MAINTENANCE vehicle", r.status_code)
    # duplicate exception
    r1 = client.post(f"{API}/routes/{rid}/exceptions", headers=world["ship1"], json={"category": "OTHER"})
    print("exception on completed route", r1.status_code)

def test_p2_drive_by(client, world):
    a = confirmed(client, world, lat=10.7790, lng=106.7020)
    rid = make_route(client, world, [a])["route_id"]
    client.post(f"{API}/routes/{rid}/start", headers=world["ship1"])
    # ~110 m from stop
    r = client.post(f"{API}/routes/{rid}/gps", headers=world["ship1"], json={"lat": 10.7800, "lng": 106.7020, "speed_kmh": 40, "timestamp": iso(-5)})
    print("gps", r.status_code, r.json().get("completed_stops"))
    print("order", client.get(f"{API}/orders/{a['order_id']}", headers=world["kh1"]).json()["status"])
    print("cust notes", [n["title"] for n in notes(client, world, "kh1")])
    print("fail after", client.post(f"{API}/routes/{rid}/orders/{a['order_id']}/fail", headers=world["ship1"], json={"reason": "khách vắng"}).status_code)

def test_p3_locked_shipper(client, world):
    a = confirmed(client, world, lat=10.7790, lng=106.7020)
    rid = make_route(client, world, [a])["route_id"]
    client.post(f"{API}/routes/{rid}/start", headers=world["ship1"])
    sid = shipper_id(client, world, 0)
    sid2 = shipper_id(client, world, 1)
    print("lock", client.post(f"{API}/shippers/{sid}/lock", headers=world["nv1"]).status_code)
    print("order", client.get(f"{API}/orders/{a['order_id']}", headers=world["nv1"]).json()["status"])
    print("cancel", client.post(f"{API}/orders/{a['order_id']}/cancel", headers=world["nv1"], json={}).status_code)
    print("reroute", client.post(f"{API}/routes", headers=world["nv1"], json={"shipper_id": sid2, "order_ids": [a["order_id"]], "depot": DEPOT}).status_code)
    print("shippers", [(s["shipper_id"], s["status"]) for s in client.get(f"{API}/shippers?include_locked=true", headers=world["nv1"]).json()])
    print("route", client.get(f"{API}/routes/{rid}", headers=world["nv1"]).json()["status"])
    print("routes endpoints", [r.path for r in __import__("logistics_ext.main", fromlist=["app"]).app.routes if "route" in getattr(r, "path", "") and "ext" in getattr(r, "path", "")])

def test_p4_no_vehicle_capacity(client, world):
    o = client.post(f"{API}/orders", headers=world["kh1"], json={"items": [{"item_name": "Tủ", "quantity": 1, "weight_kg": 90000}], "delivery_address": "Q1", "lat": 10.78, "lng": 106.70}).json()
    client.post(f"{API}/orders/{o['order_id']}/confirm", headers=world["nv1"])
    r = client.post(f"{API}/routes", headers=world["nv1"], json={"shipper_id": shipper_id(client, world, 0), "order_ids": [o["order_id"]], "depot": DEPOT, "optimize": False})
    print("90 tấn không xe", r.status_code)

def test_p5_downstream_alert(client, world):
    a = confirmed(client, world, lat=10.7790, lng=106.7020, deadline=iso(6 * 3600))
    b = confirmed(client, world, user="kh2", lat=10.8300, lng=106.7600, deadline=iso(120))
    rid = make_route(client, world, [a, b])["route_id"]
    client.post(f"{API}/routes/{rid}/start", headers=world["ship1"])
    r = client.post(f"{API}/routes/{rid}/gps", headers=world["ship1"], json={"lat": 10.7770, "lng": 106.7010, "speed_kmh": 30, "timestamp": iso(-5)})
    j = r.json()
    print("delay_risk", j["delay_risk"], "alerts", client.get(f"{API}/alerts", headers=world["nv1"]).json())
    print("stop_etas", [(s["order_id"], s["eta_min"], s["delay_risk"]) for s in j["route"]["live"]["stop_etas"]])
    print("suggestions", client.get(f"{API}/routes/{rid}/reopt-suggestions", headers=world["nv1"]).json())

def test_p7_over5(client, world):
    os_ = [confirmed(client, world, user="kh1", lat=10.7800 + i * 0.002, lng=106.7020 + (i % 3) * 0.002) for i in range(6)]
    r = make_route(client, world, os_, optimize=True)
    print("6 điểm optimize=True -> optimized =", r["optimized"])
    os2 = [confirmed(client, world, user="kh2", lat=10.7800 + i * 0.002, lng=106.7020 + (i % 3) * 0.002) for i in range(3)]
    r = make_route(client, world, os2, optimize=True, shipper=1)
    print("3 điểm optimize=True -> optimized =", r["optimized"])
