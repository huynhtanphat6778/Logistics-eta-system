import sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend" / "tests_ext"))
from test_ext_flow import API, DEPOT, confirmed, shipper_id  # noqa
from conftest import PASSWORD, _login

def test_race(client, world, monkeypatch):
    from logistics_ext.adapters import legacy_eta as legacy
    real = legacy.optimize_sequence
    def slow(depot, orders):
        time.sleep(0.5)   # mô phỏng độ trễ OSRM
        return real(depot, orders)
    monkeypatch.setattr(legacy, "optimize_sequence", slow)
    a = [confirmed(client, world, lat=10.7790, lng=106.7020), confirmed(client, world, user="kh2", lat=10.7795, lng=106.7025)]
    b = [confirmed(client, world, lat=10.7800, lng=106.7030), confirmed(client, world, user="kh2", lat=10.7805, lng=106.7035)]
    sid = shipper_id(client, world, 0)
    out = {}
    def go(k, orders):
        out[k] = client.post(f"{API}/routes", headers=world["nv1"], json={"shipper_id": sid, "order_ids": [o["order_id"] for o in orders], "depot": DEPOT, "optimize": True}).status_code
    ts = [threading.Thread(target=go, args=(i, o)) for i, o in enumerate((a, b))]
    [t.start() for t in ts]; [t.join() for t in ts]
    print("status codes", out)
    routes = client.get(f"{API}/routes", headers=world["nv1"]).json()
    print("routes for same shipper:", [(r["route_id"], r["shipper_id"], r["status"]) for r in routes])
