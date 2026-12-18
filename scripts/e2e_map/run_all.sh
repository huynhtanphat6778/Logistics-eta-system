#!/bin/bash
# Kiểm thử bản đồ đội xe trong Chrome thật (cần: frontend đã build `npm run build`, pip playwright, Chrome).
# Tile/style OpenGIS được GIẢ LẬP (xem browser.py). Mỗi chế độ: CSDL mới, dựng dữ liệu qua API, chạy kiểm thử trình duyệt
HERE="$(cd "$(dirname "$0")" && pwd)"; export E2E_DIR="${E2E_DIR:-/tmp/e2e}"; mkdir -p "$E2E_DIR"
cd "$HERE/../../backend"
rc=0
for mode in ok style_down tiles_down; do
  pkill -f "uvicorn logistics_ext.main:app --port 8000"; sleep 1; rm -f "$E2E_DIR"/*.db
  (EXT_ADMIN_USER=admin1 EXT_ADMIN_PASSWORD='Matkhau#2026' EXT_DB_PATH="$E2E_DIR"/ext.db TRIP_DB_PATH="$E2E_DIR"/trips.db \
   OSRM_BASE_URL=http://127.0.0.1:9 OSRM_CACHE_TTL_S=0 MAX_STOPS_PER_TRIP=50 \
   python -m uvicorn logistics_ext.main:app --port 8000 > "$E2E_DIR"/server.log 2>&1 &)
  for i in $(seq 30); do curl -sf http://127.0.0.1:8000/ext/api/health >/dev/null && break; sleep 1; done
  python3 "$HERE/seed.py" >/dev/null || exit 1
  echo "== $mode"; timeout 300 python3 "$HERE/browser.py" $mode 2>&1 | grep -E "^(PASS|FAIL)|đạt|Error" || rc=1
done
pkill -f "uvicorn logistics_ext.main:app --port 8000"
exit $rc
