# Báo cáo kiến trúc (mục B) — Lần #1, 18/12/2026

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Phạm vi: so kiến trúc mô tả (`docs/architecture/*`, `docs/cau-truc-du-an.md`, `docs/extension.md` kể cả bảng Phase 5, `docs/migration/*`) với bản đồ phụ thuộc thật (`evidence/2026-12-18.md` §3–4) và mã. Chỉ đọc mã + `git grep` + một phép đo tổng hợp ngoài repo (§4.3). Chi tiết từng vấn đề ở `ISSUES.md`; báo cáo chỉ dẫn mã. Vấn đề đã có (AUD-001..013, F-01..F-09) được dẫn lại, không tính mới.

## Tóm tắt
| Nhóm | Kết luận | Mã |
|---|---|---|
| Phân lớp `api → services → core/adapters → app/src` | Đạt: các quy tắc F-01..F-03 đã dọn và còn đúng (§1). Lệch nhỏ ở adapter/test bảo vệ | AUD-020 |
| Tài liệu kiến trúc | Mô tả cấu trúc cũ (trước Phase 3–4) ở thì hiện tại | AUD-018 |
| Phụ thuộc không hợp lý | `sys.path` (đã biết F-02), 2 bản `route_selector` (đã biết AUD-007), 2 client OSRM | AUD-007, AUD-019 |
| Hai hệ thống ETA/tracking song song | Chung kho chuyến, hai cổng ghi, không đối soát | AUD-017 (+AUD-006) |
| Khả năng mở rộng | Chỉ 1 worker; OSRM đồng bộ trong khóa DB; `/monitor` N+1 | AUD-014, 015, 016 |

Không có CRITICAL. 0 HIGH mới, 4 MEDIUM mới (014–017), 3 LOW mới (018–020).

## 1. Kiến trúc mô tả vs thực tế

| Quy tắc đã công bố (nguồn) | Kiểm | Kết quả |
|---|---|---|
| Hướng phụ thuộc `logistics_ext → app → {eta_model, osm, src}` (`cau-truc-du-an.md:27-31`) | evidence §3.2 | Đúng. `src`, `osm` không import gói khác; `eta_model → osm` duy nhất (training) |
| `adapters/legacy_eta.py` là nơi duy nhất `import app...` | `git grep` import `app`/`osm`/`delay_risk_detector`/`trip_tracker` trong `logistics_ext/` | Đúng: chỉ `legacy_eta.py:12-30` (+ `main.py:19` lắp ghép, hợp lý). F-01/F-02 đã dọn (Phase 3). Lệch nhỏ về bản chất adapter: AUD-020 |
| `api/` không viết SQL | `grep SELECT\|INSERT` trong `api/` | Đúng, trừ `deps.py:26` (tra người dùng, biên chấp nhận được). F-03 đã dọn |
| `services/` không import FastAPI | grep `fastapi`, `logistics_ext.api` trong `services/` | Đúng (0 kết quả) |
| `core/` không import tầng khác | grep import tương đối/`logistics_ext` trong `core/` | Đúng (0 kết quả) |
| `lifecycle/notifications/idempotency` dùng chung | `services/shared/` | Đúng, khớp `backend-architecture.md` mục 2 |
| `app/`, `src/` nguyên trạng (vùng bảo vệ) | Phase 3-4 chỉ chạm `logistics_ext/` + tài liệu | Không kiểm lại lịch sử git (chưa kiểm) |
| Bảng Phase 5 (`extension.md`): vẽ bản đồ / tính đường / theo dõi GPS / ETA / tối ưu | đọc `endpoints.py:327-420`, `realtime_eta_service.py:78-101`, `reopt_service.py:110` | Đúng về ranh giới; ghi "endpoint nhận GPS gọi OSRM+ML đồng bộ" đúng (`endpoints.py:392`). Thiếu: có hai client OSRM (AUD-019) |
| Hai CSDL SQLite tách biệt có chủ ý (`target-architecture.md:48-56`, `data-flow.md:113`) | `trips.db` / `logistics_ext.db` | Đúng như mô tả, nhưng hệ quả chưa được nêu (AUD-017) |

Điểm tốt đã kiểm (giữ nguyên): giao dịch `db.tx()` + `after_commit` (sửa F-04), SQL tham số hóa (xem `CODE_QUALITY_REPORT` §1.2), `ExtError`/`guard()` nhất quán, `create_route` hoàn tác chuyến mồ côi khi lỗi (`routes_service.py:150-153`), bổ sung test kiến trúc (`test_architecture_rules.py`).

## 2. Cấu trúc thư mục, module, nhất quán

- Thực tế: `backend/{app,src,logistics_ext(adapters,api,core,ml,schemas,services/7 gói,web),tests,tests_ext}` + `eta_model/ osm/ data/ gps_data/ scripts/ docker/ osrm/` ở gốc (evidence §1). Cấu trúc hợp lý cho quy mô; không đề xuất tái cấu trúc (đồng ý kết luận `migration-plan.md`).
- Lệch tài liệu → **AUD-018** (LOW): `data-flow.md`, `backend-architecture.md`, `target-architecture.md`, `module-dependencies.md` còn tên file phẳng/"VI PHẠM F-01"; `cau-truc-du-an.md` mô tả `src/` sai, thiếu `osm/`, `ml/`, "376 test"; "15 bảng" vs 19.
- Hai UI cho cùng nghiệp vụ: React `frontend/` (12 trang) và UI tĩnh `logistics_ext/web/` (evidence §4.2). Phần lớn route `/ext/api/orders|routes|simulate|alerts` chỉ UI tĩnh gọi. Có chủ ý (`frontend-architecture.md` mục 2), không phải lỗi; chỉ cần biết khi đánh giá "chức năng chưa có".
- Trùng/phân tán: haversine ×9 (AUD-008), 2 `route_selector` (AUD-007), `escapeHtml`/DP/`_row_or_404` (AUD-009).

## 3. Phụ thuộc không hợp lý và vi phạm phân lớp

### 3.1 Adapter và `sys.path` (AUD-020; F-02 đã biết)
- `app/__init__.py:9-13` sửa `sys.path` mỗi lần import; `legacy_eta.py:28,30` import tên trần `delay_risk_detector`, `trip_tracker` **phụ thuộc thứ tự**: dòng 12-14 (`from app...`) phải chạy trước dòng 28. Hiện đúng; một công cụ sắp xếp import tự động có thể phá (chưa kiểm cấu hình isort/ruff — repo không dùng). Danh sách đầy đủ cơ chế `sys.path` ở evidence §3.1; ghi nhận không tính mới (F-02).
- Adapter gọi hàm handler HTTP của `app` (`legacy_eta.py:45,61,74,164`) và hàm private `_max_stops_per_trip` (`:39`), nên phải dịch `HTTPException → ExtError`; ba hàm sửa tay dict `trip["stops"]` (`:91-157`). Docstring nói "chỉ gọi hàm công khai". Đúng ý đồ "một file chịu đổi" nhưng bề mặt lớn hơn mô tả.
- Test bảo vệ `_FORBIDDEN_ROOTS` hẹp (chỉ `services/`, 4 gốc tên).
- `logistics_ext/main.py` sửa `app` của hệ gốc lúc import và chạy `bootstrap_*()` (`main.py:80-84`).

### 3.2 Hai hệ thống ETA/tracking song song (AUD-017, AUD-006)
| | `app` `/api/v1` | `logistics_ext` `/ext/api` |
|---|---|---|
| Xác thực | không (AUD-006) | token + vai trò (evidence/CODE_QUALITY §1.1) |
| Kho chuyến | `trip_state_service` (RAM + `trips.db`, JSON mỗi chuyến) | **dùng lại** kho này qua adapter + `logistics_ext.db` (19 bảng) |
| Cổng nhận GPS | `POST /gps/ingest` | `POST /routes/{id}/gps` → `legacy.ingest_gps` → chính hàm của `/gps/ingest` |
| Ghi hệ quả nghiệp vụ | không | `route_stops`, `eta_logs`, `delay_alerts`, `gps_locations`, đơn → DELIVERED |
| Client | React trang "Theo dõi GPS" | React trang chủ (`/monitor`), UI tĩnh |

Hai hệ thống thực chất là **một lõi ETA, hai mặt tiền**; phần mở rộng "chiếu" kết quả sang CSDL của nó chỉ khi gửi GPS qua `/ext`. Do không có chủ sở hữu duy nhất cho trạng thái chuyến và không đối soát, `reset`/`ingest` qua `/api/v1` làm hai CSDL lệch (kịch bản chi tiết: AUD-017). Về lâu dài việc gộp cổng ghi quan trọng hơn việc tách domain.

### 3.3 OSRM (AUD-019)
`osm/routing` (requests + cache, cho ETA/replay/so sánh tuyến) và `src/osrm_client.py` (urllib + retry, cho multistop/reopt) cùng đọc `OSRM_BASE_URL` nhưng khác timeout/retry/cache; mặc định là máy chủ demo công cộng (`osrm_config.py:4-5`).

### 3.4 Đã biết, chỉ dẫn lại
`route_selector` 2 bản → AUD-007; `sys.path` → F-02; haversine → AUD-008; nuốt lỗi OSRM/ETA → AUD-010.

## 4. Khả năng mở rộng

Nền: chạy 1 tiến trình `uvicorn logistics_ext.main:app` (`Dockerfile:50`, `start.*`), SQLite, sync endpoint chạy trong threadpool.

### 4.1 Chỉ 1 worker — AUD-014
Tất cả trạng thái dùng chung nằm trong RAM tiến trình: kho chuyến (`trip_state_service.py:202-205` nạp 1 lần), khóa theo chuyến/tuyến, `gps_limiter`/`login_limiter`, hàng đợi thông báo. Ràng buộc chỉ có trong comment. SQLite không đặt WAL/`busy_timeout`. Chưa chạy thử nhiều worker.

### 4.2 OSRM đồng bộ trong yêu cầu GPS và trong khóa DB — AUD-015
Đường nhận GPS `/ext/api/routes/{id}/gps` (sync) làm tuần tự: (1) `legacy.ingest_gps` → OSRM `route` + ML (`endpoints.py:392`, bên ngoài DB); (2) `db.tx()` → `sync_after_gps` → ghi bảng + `reopt` gọi OSRM `table` (**bên trong** khóa DB toàn cục, `service.py:38,75`, `reopt_service.py:110-112`). Mỗi ping tốn ≥ 2 lần gọi OSRM (ETA + ma trận), hai khóa lồng nhau (`_route_locks`, `trip_lock`). Với OSRM công cộng, giới hạn lượt gọi sẽ chạm nhanh khi nhiều xe (giả thuyết, chưa đo).

### 4.3 `/monitor` poll 12 s — AUD-016
Trang chủ staff poll `/ext/api/monitor` mỗi 12 s mỗi tab (`HomeDashboardPage.jsx:357`); `monitor` = 4N truy vấn + N deepcopy + N lần DP (N = số tuyến PLANNED/IN_PROGRESS, không giới hạn). Số đo tổng hợp (script ngoài repo, không phải dữ liệu thật): DP 3.000 điểm ≈ 12 ms, deepcopy 2 hình học ≈ 2 ms → ước tính 50 tuyến ≈ 0,7 s CPU/lần poll/tab. Ngược lại tiết kiệm: WebSocket `/ws/trips` thay polling 10 s cho trang Theo dõi (`realtime.py:21`, 2 s/lần, chỉ gửi khi đổi).

### 4.4 Ghi chú nhỏ (không lập mã riêng)
- `TripStateStore._persist_locked` (`trip_state_service.py:220-231`) tuần tự hóa toàn bộ JSON chuyến, gồm `planned_geometry` và `remaining_geometry` (có thể vài nghìn điểm), và được gọi ≥ 2 lần mỗi ping (`:418`, `:449`): chi phí ghi tăng theo độ dài tuyến, chưa đo.
- WebSocket handler `async` gọi hàm đồng bộ `get_trip_status` (deepcopy + Pydantic) mỗi 2 s mỗi kết nối ngay trên event loop (`realtime.py:30`): nhẹ ở vài kết nối, chưa đo.
- `_route_locks` (defaultdict) và `_trip_locks` chỉ thêm, không xóa: rò nhỏ theo số tuyến/chuyến trong đời tiến trình.
- Quy mô thật của tính năng: mô hình ETA chạy trong tiến trình (RandomForest `route_eta_model.joblib`), không tách service — ổn ở quy mô đồ án.

## 5. Chưa kiểm
- Chạy nhiều worker, OSRM chậm/treo, tải `/monitor` với dữ liệu thật; chỉ suy ra từ đọc mã (đánh dấu ở từng AUD).
- Lịch sử git xác nhận Phase 3–4 không chạm `app/`/`src/`.
- Cấu hình reverse proxy/triển khai thật (ngoài `docker-compose.yml`).
