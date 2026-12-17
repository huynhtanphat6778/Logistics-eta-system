# Bản đồ phụ thuộc hiện tại

## 1. Quy tắc phụ thuộc đã công bố (tự đặt ra trong `docs/cau-truc-du-an.md`)

```
api → services → core / adapters → app/ + src/
```
- `api/`: chỉ nhận request, kiểm vai trò, gọi một hàm `services/`, trả kết quả — không viết SQL.
- `services/`: luật nghiệp vụ + SQL — không import FastAPI Request/Response.
- `adapters/legacy_eta.py`: nơi **duy nhất** được `import app...`.
- `core/`: không import tầng nào khác trong gói.

## 2. Thực tế đo được — tuân thủ tốt ở 3/4 quy tắc

**`api/` → `services/`**: đúng quy tắc. Đã đọc toàn bộ `api/orders.py`, `api/exceptions.py` và
quét SQL trong `api/*.py` (`grep SELECT|INSERT|UPDATE|db.execute|db.one|db.all`): chỉ 2 file có SQL
trực tiếp là `api/auth.py` và `api/deps.py` (tra cứu người dùng cho đăng nhập/phân quyền — biên
hợp lý, không phải logic nghiệp vụ nghiệp vụ sản phẩm). Không file `api/*.py` nào khác chứa SQL
hay `db.tx(`. Mọi router còn lại đều mỏng: nhận → `guard(service_fn, ...)` → trả kết quả.

**`core/`**: đúng quy tắc — `core/config.py`, `core/errors.py`, `core/security.py`,
`core/ratelimit.py`, `core/queue.py`, `core/db.py` không import `services/`, `api/` hay `adapters/`.

**`services/` không import FastAPI Request/Response**: đúng, đã quét không thấy.

**`adapters/legacy_eta.py` là nơi duy nhất `import app...`**: **SAI** — có 3 ngoại lệ, xem mục 3.

## 3. Vi phạm quy tắc dependency — chi tiết từng chỗ (bằng chứng từ code thật)

| # | File vi phạm | Import trực tiếp từ vùng bảo vệ | Có đi qua `adapters/` không |
|---|---|---|---|
| 1 | `logistics_ext/services/simulation.py` (dòng 40-42) | `app.services.multistop_optimizer` (CostConfig, GeoStop, NoFeasibleOrderError, Stop, evaluate_order, matrices_from_osrm, optimize), `app.services.osrm_client` (OsrmClient, OsrmConfig, OsrmError) | Không |
| 2 | `logistics_ext/services/reopt.py` (dòng 38-41) | cùng 2 import trên của `app.services.*`, cộng `delay_risk_detector` và `trip_tracker` (thuộc `backend/src/`, qua `sys.path` — xem mục 4) | Không |
| 3 | `logistics_ext/services/zones.py` (dòng 13) | `app.services.route_selector.calculate_haversine_distance` — chính tác giả đã ghi chú ngay tại chỗ: *"code gốc, chỉ GỌI không sửa"* | Không |

Đối chiếu: `simulation.py` và `reopt.py` **đồng thời** cũng import `..adapters.legacy_eta as
legacy` và gọi qua đó cho phần còn lại (ví dụ `legacy.create_trip`, `legacy.get_trip`,
`legacy.parse_timestamp`) — nghĩa là adapter không bị bỏ qua hoàn toàn, chỉ bị bỏ qua cho đúng 2
nhóm hàm cụ thể (bộ tối ưu đa điểm và client OSRM của hệ gốc). Đây là vi phạm cục bộ, không phải
kiến trúc song song hoàn toàn khác.

**Không tính là vi phạm** (nêu rõ để không bị hiểu nhầm khi quét bằng công cụ tự động sau này):
`logistics_ext/main.py` dòng 19 `from app.main import app` — đây là lắp ghép ứng dụng con
(mount sub-app vào FastAPI gốc ở composition root), không phải một lời gọi nghiệp vụ lặp lại logic
của `app/`.

## 4. Phụ thuộc ẩn qua tác dụng phụ của `sys.path` — đáng chú ý thêm

`backend/app/__init__.py` khi được import sẽ tự thêm thư mục gốc repo và `backend/src/` vào
`sys.path`, để cho phép cú pháp `from eta_model.inference import ...` và `from osm.routing import
...` hoạt động bên trong `app/`. Hệ quả: dòng `from delay_risk_detector import ...` và `from
trip_tracker import ...` trong `logistics_ext/services/reopt.py` **chỉ chạy được nếu `app` đã
được import từ trước đó trong cùng tiến trình** (đúng với thực tế vì `logistics_ext/main.py` luôn
import `app.main` trước). Đây là một phụ thuộc ngầm, không khai báo tường minh (`reopt.py` không tự
thêm `backend/src` vào `sys.path`) — hoạt động đúng trong mọi đường chạy hiện tại (ứng dụng thật
qua `main.py`, test qua `tests_ext/conftest.py`) nhưng dễ vỡ nếu ai đó import `reopt.py` độc lập
mà không qua `main.py`/conftest trước.

## 5. Sơ đồ phụ thuộc thực tế (gộp luồng chính)

```
logistics_ext/web/*.js  (fetch thuần, không có nghiệp vụ)
        |
        v
logistics_ext/api/*.py  (router mỏng, guard() đổi ExtError -> HTTPException)
        |
        v
logistics_ext/services/*.py  (nghiệp vụ + SQL qua core/db.py)
        |            \
        |             \---[VI PHẠM, 3 chỗ]---> app.services.multistop_optimizer / osrm_client / route_selector
        |                                        backend/src: delay_risk_detector, trip_tracker
        v
logistics_ext/adapters/legacy_eta.py  (đường ĐÚNG quy ước)
        |
        v
app/ (api/v1/*, services/*, schemas/*)  --->  eta_model/inference/route_eta_model.py  --->  OSRM
        |
        v
backend/app's trips.db (SQLite riêng, KHÔNG chung với logistics_ext.db)
```

## 6. Không tìm thấy phụ thuộc ngược (`app/`, `src/` import từ `logistics_ext/`)

Đã quét `grep -rln "logistics_ext" app/ src/ eta_model/` (loại trừ `__pycache__`) — không có kết
quả. Hệ gốc hoàn toàn không biết tới sự tồn tại của phần mở rộng, đúng như chủ đích "chạy cạnh,
không sửa" đã ghi trong `docs/extension.md`.

## 7. Phụ thuộc frontend (tham khảo nhanh, chi tiết hơn ở `docs/architecture/frontend-architecture.md`)

`frontend/src/pages/*.jsx` → `frontend/src/services/*.js` (1 file service / nhóm chức năng: api,
authService, geocodeApi, modelApi, multiStopApi, notificationsApi, ordersApi, routesApi,
shipperApprovalApi, shipperManagementApi, trackingApi, trafficApi, vehiclesApi, vrpApi, zonesApi)
→ backend REST (`/api/v1/*` hệ gốc **và** `/ext/api/*` mở rộng, tùy trang). `frontend/` gọi cả hai
hệ thống vì chạy trên 1 local duy nhất kể từ PR #26 (`dfc3503`) — đây là thiết kế có chủ đích, không
phải rò rỉ ranh giới.
