# Sổ vấn đề (ISSUES)

Quy tắc, thang mức độ, mẫu: xem `README.md`. Mã `AUD-NNN` cố định, không đánh lại. Lần phát hiện: **Lần #1 (18/12/2026)**.
Trạng thái: MỞ · ĐANG ĐIỀU TRA · ĐÃ DUYỆT SỬA · ĐÃ SỬA · BỎ QUA.

## Bảng tóm tắt
| Mã | Tên | Mức | Trạng thái | Báo cáo | Phát hiện |
|---|---|---|---|---|---|
| AUD-001 | Nhịp dự phòng không tính điểm giao thất bại/hủy | LOW | MỞ | chưa gắn | Lần #1 (biết từ review 18/12) |
| AUD-002 | Tile server OpenGIS chưa kiểm thật | MEDIUM | MỞ | chưa gắn | Lần #1 (biết từ review 18/12) |
| AUD-003 | Chạy `tests` + `tests_ext` chung 1 tiến trình: 4 test lỗi | MEDIUM | MỞ | chưa gắn | Lần #1 |
| AUD-004 | 5 điểm giao mô phỏng nằm giữa sông Sài Gòn | LOW | MỞ | chưa gắn | Lần #1 (biết từ docs/danh_gia_ml_dl.md 5.4) |
| AUD-005 | Báo mất toàn bộ tài khoản đăng nhập khi chạy `start.ps1` | HIGH (tạm) | ĐANG ĐIỀU TRA | chưa gắn | Lần #1 (người dùng báo 18/12 21:33) |
| AUD-006 | API `/api/v1` ghi dữ liệu không cần đăng nhập (gps/ingest, trips, reset, routes) | HIGH | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-007 | `app/services/route_selector.py` trùng `src/route_selector.py`, phần chọn tuyến chỉ test dùng | MEDIUM | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-008 | Hàm haversine viết lại ở 9 nơi (3 bán kính khác nhau) | LOW | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-009 | Tiện ích trùng ở frontend/backend: `escapeHtml` x3, Douglas–Peucker x2, `_row_or_404` x3 | LOW | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-010 | Nuốt lỗi không ghi log: ETA model trả cờ "an toàn" giả, OSRM lỗi trả rỗng, `.catch(() => {})` | MEDIUM | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-011 | Code chết: `predict_eta.py` + model `.joblib`, `/gps/track`, 3 hàm chỉ test dùng, `tabs.jsx` | LOW | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-012 | File/hàm quá dài: 5 trang frontend 488–819 dòng, `App()` 598 dòng, 3 file Python > 500 dòng | MEDIUM | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-013 | Vệ sinh bảo mật: token localStorage, tài khoản demo cứng ở bundle, CORS cứng, health lộ lỗi | LOW | MỞ | CODE_QUALITY_REPORT | Lần #1 |
| AUD-014 | Chỉ chạy đúng với 1 worker: kho chuyến, khóa, rate limit, hàng đợi đều nằm trong bộ nhớ tiến trình; không có ràng buộc/tài liệu vận hành | MEDIUM | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-015 | Gọi OSRM đồng bộ khi đang giữ khóa DB toàn cục của `logistics_ext` (tạo tuyến, nhận GPS) | MEDIUM | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-016 | `/ext/api/monitor` (poll 12 s): N+1 truy vấn, deepcopy + Douglas–Peucker mỗi tuyến mỗi lần, không phân trang | MEDIUM | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-017 | Hai hệ thống theo dõi chuyến chung một kho trạng thái, hai cổng ghi, không có đối soát: `/api/v1` có thể làm lệch `logistics_ext.db` | MEDIUM | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-018 | Tài liệu kiến trúc lệch thực tế sau Phase 4 (tên file phẳng, "vi phạm F-01" đã dọn, 376 test, bảng OSRM chỉ 1 client) | LOW | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-019 | Hai client OSRM chạy ở runtime với chính sách timeout/thử lại/cache khác nhau | LOW | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-020 | Adapter `legacy_eta.py` gọi handler HTTP của `app` và sửa tay dict trạng thái; test kiến trúc chỉ quét `services/`; `main.py` có tác dụng phụ khi import | LOW | MỞ | ARCHITECTURE_REVIEW | Lần #1 |

<!-- Thêm vấn đề mới: một dòng vào bảng trên (AUD-006...) + một mục "## AUD-006" ở cuối file. -->

## AUD-001 — Nhịp dự phòng không tính điểm giao thất bại/hủy
- **Mức / Trạng thái:** LOW / MỞ
- **Vị trí:** `backend/app/services/realtime_eta_service.py:128-140` (`observed_fallback_speed_kmh`); ghi nhận tại `docs/extension.md:158`.
- **Hiện trạng:** hàm chỉ lấy điểm `status == "COMPLETED"` có `completed_at` (dòng 130). Thời gian chạy `drive_min` = giờ giao điểm COMPLETED cuối − `departed_at` (dòng 135); quãng đường chỉ cộng depot → các điểm COMPLETED (dòng 131-134). Điểm thất bại/hủy không có `completed_at` nên không vào danh sách. Docs/extension.md ghi "nhịp chạy dự phòng chỉ đếm điểm COMPLETED … ảnh hưởng nhỏ nhờ tiên nghiệm và chặn biên".
- **Nguyên nhân:** phần đường vòng/thời gian dừng ở điểm thất bại nằm trong `drive_min` nhưng quãng đường tương ứng không nằm trong `dist_km`.
- **Ảnh hưởng:** nhịp bị ước chậm hơn thực tế, chỉ ở nhánh dự phòng (OSRM lỗi) và chuyến có điểm thất bại/hủy xen giữa. Giảm nhẹ bởi tiên nghiệm `PACE_PRIOR_KM = 2.0` (dòng 124) và chặn 5–60 km/h (dòng 125). Mức độ định lượng: chưa đo.
- **Đề xuất:** tính thêm quãng đường tới điểm thất bại/hủy đã ghé (cần có toạ độ + thời điểm ghé), hoặc bỏ chuyến có điểm thất bại khỏi ước lượng nhịp. Chờ duyệt.
- **Ưu tiên:** thấp.

## AUD-002 — Tile server OpenGIS chưa kiểm thật
- **Mức / Trạng thái:** MEDIUM / MỞ
- **Vị trí:** `scripts/e2e_map/browser.py:3-5,31,57`; `frontend/src/config/mapConfig.js:6` (`OPENGIS_BASE_URL`, mặc định `https://maps.opengis.vn`).
- **Hiện trạng:** docstring ghi máy kiểm thử không truy cập được `maps.opengis.vn`; `page.route("https://maps.opengis.vn/**", handle)` giả lập style/tile; ghi rõ "KHÔNG kiểm được server OpenGIS thật". `docs/danh_gia_ml_dl.md:65` cũng nêu giới hạn truy cập này.
- **Nguyên nhân:** môi trường sandbox không có mạng tới host đó.
- **Ảnh hưởng:** đường dẫn style/tile thật (URL, định dạng, CORS, ghi công) chưa được xác nhận; lỗi chỉ lộ khi chạy thật. Mức độ lỗi thật: chưa kiểm.
- **Đề xuất:** chạy `scripts/e2e_map` (hoặc mở bản đồ thủ công) trên máy có mạng, ghi kết quả vào sổ.
- **Ưu tiên:** trung bình (trước khi demo/bảo vệ).

## AUD-003 — Chạy `tests` + `tests_ext` chung 1 tiến trình: 4 test lỗi
- **Mức / Trạng thái:** MEDIUM / MỞ
- **Vị trí:** `backend/tests_ext/test_ext_flow.py:520` (`test_delete_unknown_trip_404`); `backend/tests_ext/test_stability.py:43,59,73`. CI chạy riêng: `.github/workflows/ci.yml:51` (`pytest -q` ở `backend`), `.github/workflows/ci-ext.yml:51` (`pytest tests_ext -c pytest_ext.ini`).
- **Hiện trạng (bằng chứng do controller kiểm cùng ngày 18/12, tôi không chạy lại):** `pytest tests tests_ext` trong một tiến trình lỗi đúng 4 test: `tests_ext/test_ext_flow.py::test_delete_unknown_trip_404`, `tests_ext/test_stability.py::test_login_rate_limit_blocks_repeated_wrong_password`, `::test_login_rate_limit_is_per_account_not_whole_ip`, `::test_gps_rate_limit_blocks_flooding`. Giống hệt trên main cũ a0ba78f (kiểm bằng worktree). Chạy riêng đều qua: tests 403, tests_ext 138 (tại 16e746f).
- **Nguyên nhân:** chưa điều tra (nghi: trạng thái toàn cục dùng chung giữa hai bộ test, vd. bộ đếm rate-limit — chưa kiểm).
- **Ảnh hưởng:** CI xanh vì tách riêng; ai chạy chung sẽ thấy lỗi giả. Độ tin cậy của cách cô lập: chưa kiểm.
- **Đề xuất:** điều tra cô lập (chạy từng cặp file) ở task sau; trong lúc chờ, giữ chạy riêng như README.
- **Ưu tiên:** trung bình.

## AUD-004 — 5 điểm giao mô phỏng nằm giữa sông Sài Gòn
- **Mức / Trạng thái:** LOW / MỞ
- **Vị trí:** `docs/danh_gia_ml_dl.md:156-158` (mục 5.4); nhắc lại `:233` (mục 6.5). Dữ liệu ở `data/`, `gps_data/` (vùng bảo vệ).
- **Hiện trạng:** ORD017, ORD053, ORD058, ORD065, ORD076 nằm giữa sông Sài Gòn, cách bờ 29–101 m (số liệu từ tài liệu, chưa đo lại ở Task 1). Dữ liệu là mô phỏng. Kho `TRIP_101` (10.7691, 106.7064) cũng trên sông 34 m (đã đổi trong code mẫu theo mục 6.5).
- **Nguyên nhân:** bộ sinh dữ liệu rải điểm ngẫu nhiên trong phường ven sông.
- **Ảnh hưởng:** dữ liệu mô phỏng thiếu thực tế; không ảnh hưởng kết quả đã đo theo tài liệu.
- **Đề xuất:** để nguyên (vùng bảo vệ); ghi chú khi trình bày. Chỉ sinh lại nếu được duyệt.
- **Ưu tiên:** thấp.

## AUD-005 — Báo mất toàn bộ tài khoản đăng nhập khi chạy `start.ps1`
- **Mức / Trạng thái:** HIGH (tạm, chờ xác nhận) / ĐANG ĐIỀU TRA
- **Vị trí:** `backend/logistics_ext/core/db.py:15` (`DEFAULT_DB`, ghi đè bằng env `EXT_DB_PATH` ở dòng 249); `backend/logistics_ext/main.py:29-84` (`bootstrap_*`).
- **Hiện trạng:** người dùng báo 18/12 21:33 mất hết tài khoản. Đã kiểm: DB mặc định `backend/logistics_ext/core/data/logistics_ext.db`, bị gitignore (`.gitignore:29`); chỉ có một `DELETE FROM users` trong mã: `services/fleet_management/shipper_profile_service.py:99-100` (từ chối shipper đang chờ duyệt, theo `user_id`); không có xoá hàng loạt; `start.ps1` chỉ `Remove-Item` marker `.venv\.requirements-*` (dòng 49). `bootstrap_admin` chỉ tạo tài khoản khi có env `EXT_ADMIN_USER`/`EXT_ADMIN_PASSWORD` (main.py:29-36), tương tự staff/demo customer. Đã kiểm (`git show --stat f4d2cf5`, 17/12, PR #34 "bỏ tự động tạo tài khoản nhân viên/demo, chuyển thành tùy chọn"; sửa `main.py`, `start.ps1`, `start.sh`): từ đó không còn tự tạo tài khoản nhân viên/demo. Chưa kiểm: máy người dùng (không truy cập được).
- **Nguyên nhân:** chưa xác định. Giả thuyết: file DB trên máy người dùng bị thay bằng file mới rỗng (đổi đường dẫn/`EXT_DB_PATH`, chạy từ bản sao khác, hoặc xoá tay), sau đó không có tài khoản tự tạo vì thiếu biến môi trường bootstrap.
- **Ảnh hưởng:** nếu đúng là mất dữ liệu người dùng thì CRITICAL; hiện chưa có bằng chứng nên chưa xếp mức đó.
- **Đề xuất:** chờ kết quả lệnh PowerShell của người dùng (đường dẫn DB thực tế, kích thước/ngày sửa file, giá trị `EXT_DB_PATH`, `EXT_ADMIN_*`); sau đó kết luận hoặc đề xuất cảnh báo/sao lưu — chờ duyệt.
- **Ưu tiên:** cao cho việc xác minh.

## AUD-006 — API `/api/v1` ghi dữ liệu không cần đăng nhập
- **Mức / Trạng thái:** HIGH / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `backend/app/api/v1/endpoints.py:321` (POST `/gps/ingest`); `backend/app/api/v1/trips.py:153` (POST `/trips`), `:209` (POST `/trips/{id}/reset`), `:183` (GET `/trips`); `backend/app/api/v1/real_routes.py:29` (POST `/routes/compare`); `backend/app/api/v1/endpoints.py:60-65` (POST `/routes/multistop`); `backend/logistics_ext/api/realtime.py:21` (WebSocket `/ws/trips/{id}`, ghi chú "không yêu cầu đăng nhập" ở docstring dòng 24). Đăng ký router: `backend/app/main.py:104-123`; gắn chung vào cùng ứng dụng ở `backend/logistics_ext/main.py:16,80`; cổng publish `docker-compose.yml:19-20` (`"8000:8000"`).
- **Hiện trạng:** `grep -n "Depends\|Header(" backend/app` chỉ thấy `X-API-Key` ở `DELETE /trips/{id}` (`trips.py:188-201`). Mọi route còn lại của `app` (14 route `/api/v1` + `/health`) không có kiểm tra danh tính. Ngược lại script AST/regex trên `logistics_ext/api/*.py` (chữ ký hàm) cho thấy mọi route `/ext/api` đều có `require(...)`/`current_user` trừ 4 route cố ý công khai: `/auth/register`, `/auth/login`, `/health`, WebSocket. Frontend gọi `ingestGps`/`resetTrip`/`createTrip` qua `API_BASE_URL` (`frontend/src/services/trackingApi.js:3`) không kèm token, nên chặn thẳng sẽ làm hỏng trang Theo dõi chuyến.
- **Nguyên nhân:** `app/` là hệ thống ETA có trước phần mở rộng; auth chỉ được thêm cho `/ext/api` (README.md:87 nêu rõ chỉ DELETE dùng khóa tĩnh). `logistics_ext.main` gắn cả hai lên cùng cổng.
- **Ảnh hưởng:** bất kỳ ai tới được cổng 8000 có thể: tạo/đặt lại chuyến bất kỳ, đẩy GPS giả vào chuyến của shipper (làm sai ETA, cảnh báo, và `completed_at` của điểm giao — các điểm này được `/ext/api` đọc lại), kích hoạt tính OSRM/ML tốn tài nguyên (không có rate limit ở `app`; `gps_limiter`/`login_limiter` chỉ áp ở `/ext/api`, `routes.py:8`, `auth.py:6`). Bỏ qua kiểm soát sở hữu tuyến của `/ext/api/routes/{id}/gps`. Chưa kiểm bằng gửi thật (chỉ đọc code); với triển khai chỉ chạy localhost thì rủi ro thấp hơn. Chưa xếp CRITICAL vì chưa có bằng chứng bị khai thác và mặc định chạy local.
- **Đề xuất:** (chờ duyệt) (a) yêu cầu token (hoặc khóa dịch vụ cho thiết bị GPS) cho các route ghi của `app`; (b) hoặc ít nhất đặt rate limit + giới hạn kích thước; (c) ghi rõ trong README rằng cổng 8000 không được mở ra mạng ngoài khi chưa làm (a). Cần cập nhật `trackingApi.js` kèm token nếu làm (a).
- **Ưu tiên:** cao (trước khi triển khai ngoài máy cá nhân).

## AUD-007 — `app/services/route_selector.py` trùng `src/route_selector.py`; phần chọn tuyến chỉ test dùng
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `backend/app/services/route_selector.py:1-320` (`select_route` :215, `select_route_with_fallback`, `fill_osrm_fallback`, `needs_osrm_fallback`, `resolve_eta`, `NoValidRouteError` :11) và `backend/src/route_selector.py` (289 dòng, cùng các hàm).
- **Hiện trạng:** hai bản độc lập (không phải shim), trùng 7 tên hàm (`select_route`, `select_route_with_fallback`, `fill_osrm_fallback`, `needs_osrm_fallback`, `resolve_eta`, `_parse_drivable`, `NoValidRouteError`/`RouteCandidate`/`SelectionResult`); `diff` cho 516 dòng khác (evidence 18/12 §3.2). Runtime chỉ dùng: `src` qua `real_routes.py:12` (`from route_selector import ... select_route`), còn bản `app` chỉ được `calculate_haversine_distance` (`endpoints.py:26`, `legacy_eta.py:27`, `zones_service.py:15`) dùng; `git grep "select_route"` trong `app/`, `logistics_ext/` không có gọi nào tới bản `app` ngoài chính nó (`route_selector.py:316`). Bản `app` được giữ sống bằng `tests/test_app_route_selector.py:10`, `tests/test_bugs_found.py:13`. Hai lớp `NoValidRouteError` khác gốc: bản `app` kế thừa `Exception` (`app/services/route_selector.py:11`), bản `src` kế thừa `ValueError` (`src/route_selector.py:37`).
- **Nguyên nhân:** sao chép khi tách `src/` (bản gốc) và `app/` (bản đã chỉnh cho API) rồi API chuyển sang dùng bản `src`; không dọn bản cũ (docs/architecture.md:101 nêu hai bản multistop tương tự).
- **Ảnh hưởng:** ~300 dòng + ~2 file test bảo trì cho mã không chạy ở runtime; test xanh trên bản `app` không chứng minh hành vi bản `src` đang dùng thật; sửa lỗi một bản dễ bỏ sót bản kia. Mức độ lệch hành vi thực: chưa kiểm từng ca.
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ) chuyển `calculate_haversine_distance` về một nơi (xem AUD-008), xoá phần chọn tuyến ở bản `app` cùng test tương ứng; hoặc hợp nhất thành một bản duy nhất.
- **Ưu tiên:** trung bình.

## AUD-008 — Hàm haversine viết lại ở 9 nơi (3 bán kính khác nhau)
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `backend/app/services/realtime_eta_service.py:66` (R=6371.0 km); `backend/app/services/route_selector.py:103` (6371.0 km, nhận tuple); `backend/app/services/trip_state_service.py:69` (6371.0 km); `backend/app/services/trip_replay_service.py:26` (`_dist_m`, 6371000 m, nhận [lng,lat]); `osm/routing/route_matcher.py:4` (6371000 m); `osm/routing/candidate_routes.py:37` (`_meters_between`, 6371000 m); `data/pipeline/prepare_trips_data.py:78` (6371.0088 km); `data/scripts/build_measured_trips.py:44` (m); `data/scripts/make_od_pairs.py:68` (km, nhận tuple).
- **Hiện trạng:** 9 cài đặt, đơn vị km/m và kiểu tham số (lat,lon rời / tuple / [lng,lat]) khác nhau; `legacy_eta.py:27` đã gom một bản qua adapter (F-01) nhưng chỉ cho `logistics_ext`.
- **Nguyên nhân:** mỗi nhóm viết riêng; `app/`, `osm/`, `data/` không có module địa lý dùng chung.
- **Ảnh hưởng:** chênh số học nhỏ (6371 vs 6371.0088 ≈ 0,0001%) nên chưa gây sai nghiệp vụ; rủi ro là nhầm đơn vị/thứ tự (lng,lat) khi gọi. Chưa kiểm có chỗ nào gọi nhầm.
- **Đề xuất:** (chờ duyệt) một module haversine chung trong `osm/` hoặc `app/services`, các nơi còn lại import; không cấp bách.
- **Ưu tiên:** thấp.

## AUD-009 — Tiện ích trùng ở frontend/backend: `escapeHtml` x3, Douglas–Peucker x2, `_row_or_404` x3
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `frontend/src/components/map/DeliveryPopup.js:5` (xuất ra, được `DeliveryMarkers.js:3` dùng) và `frontend/src/components/map/FleetVehicleMarkers.js:5` (bản riêng, giống từng dòng) và `backend/logistics_ext/web/common.js:22` (`esc`, UI tĩnh); Douglas–Peucker: `frontend/src/components/map/FleetVehicleMarkers.js:130` (`simplifyLine`, dùng :183) và `backend/logistics_ext/services/route_optimization/routes_service.py:160` (`simplify_linestring`, dùng :205); `_row_or_404`: `vehicles_service.py:15`, `zones_service.py:34`, `exceptions_service.py:42`.
- **Hiện trạng:** hai `escapeHtml` React giống hệt nhau (5 lần `.replace`); `FleetVehicleMarkers.js` không import bản của `DeliveryPopup.js`. Hai Douglas–Peucker cùng dung sai `2e-5` (~2 m); `docs/extension.md:125` ghi cố ý "backend trước khi gửi, và lần nữa ở trình duyệt" — lần hai trên đường đã đơn giản hóa không bỏ thêm điểm đáng kể (chưa đo). Ba `_row_or_404` cùng khuôn (SELECT theo id, ném `ExtError(404)`).
- **Nguyên nhân:** viết cục bộ theo từng module; UI tĩnh `web/` không dùng chung bundle với React.
- **Ảnh hưởng:** thay đổi quy tắc escape/dung sai phải sửa nhiều nơi. Không có sai chức năng đã thấy.
- **Đề xuất:** (chờ duyệt) `FleetVehicleMarkers.js` import `escapeHtml` từ `DeliveryPopup.js` (hoặc đưa vào `lib/`); giữ DP hai phía nếu muốn (đã có ghi chú), hoặc bỏ bản trình duyệt.
- **Ưu tiên:** thấp.

## AUD-010 — Nuốt lỗi không ghi log
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `eta_model/inference/route_eta_model.py:110,126` (`except Exception: return None`), `:161` (`except Exception: return {"ratio_clamped": False, "out_of_domain": False, ...}`); `backend/app/api/v1/endpoints.py:122` (`except Exception: route_geo = None`); `osm/routing/candidate_routes.py:61` (OSRM lỗi → `return []`); `backend/app/api/v1/model_info.py:28`; frontend `frontend/src/pages/HomeDashboardPage.jsx:278,281,284` và `frontend/src/main.jsx:264,561` (`.catch(() => {})`).
- **Hiện trạng:** quét toàn bộ `except` ở mã chạy thật (loại trừ test) bằng script đọc file: 21 file Python có `except Exception`/`except:` (11 trong `logistics_ext`); trong `logistics_ext` mọi chỗ đều `logger.exception/warning` hoặc `raise` (kiểm tay các dòng liệt kê) — tốt. Chỉ phần `eta_model/`, `app/`, `osm/` có chỗ im lặng. Đáng chú ý nhất `route_eta_model.py:161`: nếu việc kiểm tra miền dữ liệu bị lỗi bất kỳ, hàm trả `out_of_domain: False, ratio_clamped: False` — tức báo "an toàn" thay vì "không biết". `endpoints.py:122` mất hình học đường mà không log, đáp án vẫn trả 200. Trang chủ nuốt lỗi 3 lời gọi API, KPI hiện 0/rỗng không báo gì.
- **Nguyên nhân:** viết fallback "để không sập" mà không ghi lại.
- **Ảnh hưởng:** lỗi mô hình/OSRM/hình học khó phát hiện (không thấy trong log); cảnh báo ngoài miền huấn luyện có thể biến mất đúng lúc model gặp sự cố. Tần suất xảy ra thực tế: chưa đo.
- **Đề xuất:** (chờ duyệt) thêm `logger.warning/exception` ở các nhánh trên; `route_eta_model.py:161` trả `None`/cờ `unknown` thay vì False; trang chủ hiện thông báo lỗi nhẹ.
- **Ưu tiên:** trung bình.

## AUD-011 — Code chết / chỉ test dùng
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `eta_model/inference/predict_eta.py` (90 dòng; không file `.py` nào import; model `eta_model/models/rf_model_pipeline.joblib` chỉ được nó tham chiếu — `train_pipeline.py:18` ghi `rf_model_pipeline_test.joblib` tên khác); `backend/app/api/v1/endpoints.py:302-312` (`/gps/track`, `deprecated=True`, chỉ trả lại tham số, frontend không gọi — evidence §4.2); `backend/src/delay_risk_detector.py:193,197` (`worst_alert`, `count_by_status`), `backend/src/multistop_optimizer.py:569` (`format_replan_report`), `backend/logistics_ext/core/db.py:341` (`reset_db`) — chỉ test gọi; `frontend/src/components/ui/tabs.jsx` (không file nào import); export không dùng: `refreshCurrentUser` (`authService.js:100`), `getToken` (chỉ dùng nội bộ `api.js`), `RECOMMENDED_COLOR` (`lib/routeColors.js`); `backend/src/reopt_experiment.py` (chỉ `tests/test_reopt_experiment.py`, thử nghiệm độc lập).
- **Hiện trạng:** phát hiện bằng script đếm tên hàm/module trên mã không-test (`git ls-files`) rồi đối chiếu `git grep`; `osm/examples/*` là ví dụ, không tính. Route backend không có client (audit-log, reopt…) là chức năng chưa nối UI chứ không phải mã chết — xem evidence §4.2.
- **Nguyên nhân:** di sản các tuần đầu / công cụ phụ.
- **Ảnh hưởng:** nhầm lẫn khi đọc, `rf_model_pipeline.joblib` tăng kích thước repo; không ảnh hưởng chạy.
- **Đề xuất:** (chờ duyệt) xoá hoặc ghi chú rõ "công cụ phụ" cho `predict_eta.py` + model; xoá `tabs.jsx` và export thừa; giữ hàm test-only nếu là API thư viện.
- **Ưu tiên:** thấp.

## AUD-012 — File và hàm quá dài
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** frontend: `RouteComparePage.jsx` 819 dòng (component `RouteComparePage` ~631), `LiveTrackingPage.jsx` 815 (component ~731 dòng, từ dòng 86), `main.jsx` 789 (`App()` ~598 dòng, từ 193), `HomeDashboardPage.jsx` 754 (component ~488), `AuthPage.jsx` 554 (~524), `MultiStopPage.jsx` 535; Python (không test): `data/pipeline/prepare_trips_data.py` 732, `backend/src/multistop_optimizer.py` 693, `gps_data/scripts/gps_simulator.py` 549; hàm dài nhất: `scripts/eval_delay_warning.py:65 main` 183 dòng, `backend/app/services/realtime_eta_service.py:213 calculate_realtime_eta_and_risk` 157, `backend/app/api/v1/endpoints.py:65 plan_multistop_route` 133, `eta_model/training/train_route_eta_model.py:298 main` 124, `backend/app/services/trip_state_service.py:315 process_gps_ping` 110.
- **Hiện trạng:** đo bằng `wc -l` và AST (Python, hàm ≥ 80 dòng: 17 hàm; JS: ước tính theo dòng `function`/`const Component` kế tiếp). `logistics_ext` không có file > 500 dòng; hàm dài nhất 105 (`simulation_service.py:183`). Frontend trang lớn không có test (evidence §2.3: không test cho `AuthPage`, `HomeDashboardPage`, `LiveTrackingPage`, `RouteComparePage`, `MultiStopPage`). ESLint đã cảnh báo 3 chỗ hook ở các file này (`LiveTrackingPage.jsx:164`, `RouteComparePage.jsx:211,216`) (evidence §2.2).
- **Nguyên nhân:** mỗi trang gói state + gọi API + render trong một component.
- **Ảnh hưởng:** khó đọc/khó test, rủi ro hồi quy khi sửa; ESLint `set-state-in-effect` đã xuất hiện ở các file này.
- **Đề xuất:** (chờ duyệt) tách hook dữ liệu (`useTrip…`) và các khối render con khỏi 5 trang lớn; tách `plan_multistop_route`/`calculate_realtime_eta_and_risk` thành bước nhỏ. Làm dần, kèm test.
- **Ưu tiên:** trung bình.

## AUD-013 — Vệ sinh bảo mật (nhỏ)
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `frontend/src/services/api.js:10-18` (token trong `localStorage`); `backend/logistics_ext/core/security.py:41-62` (token HMAC không thu hồi được, TTL 8 giờ); `frontend/src/pages/AuthPage.jsx:29-30,102` (tài khoản `demo`/`demo12345` cứng + nút "Vào nhanh" luôn hiện); `backend/app/main.py:68-81` (danh sách CORS cứng 4 origin localhost); `backend/logistics_ext/services/shared/health.py:25` (`str(exc)` trả ra `/ext/api/health` công khai); `backend/app/api/v1/geocode.py:24-` (công khai, khóa toàn cục 1 request/giây tới Nominatim); `backend/logistics_ext/web/common.js:49` dùng `sessionStorage` (tốt hơn bản React); `frontend/src/components/map/DriverMarker.js:27-30` đưa `lastTimestamp` thẳng vào HTML popup không escape.
- **Hiện trạng:** (1) `localStorage` đọc được bởi mọi script cùng origin nên một lỗ XSS sẽ lộ token; hiện chưa thấy XSS: mọi giá trị người dùng ở popup đi qua `escapeHtml`, riêng `lastTimestamp` không escape nhưng phải qua `datetime.fromisoformat` (`trip_state_service.py:62`, ném lỗi nếu có ký tự lạ) nên không chèn được thẻ HTML — chưa thử gửi thật. (2) Không có endpoint đăng xuất phía server; khóa tài khoản vẫn có hiệu lực ngay vì `current_user` tra DB (`deps.py:25-27`) — tốt. (3) Tài khoản demo chỉ tồn tại ở server khi `EXT_BOOTSTRAP_DEMO=1`; nếu bật, mật khẩu công khai trong mã. (4) CORS không đọc biến môi trường; deploy với origin khác `localhost:5173/5174` thì trình duyệt chặn (cùng origin qua `StaticFiles` ở cổng 8000 thì không ảnh hưởng). (5) `/ext/api/health` công khai trả thông điệp lỗi DB thô khi hỏng. (6) bất kỳ ai cũng có thể làm cạn hạn mức 1 request/giây của geocode dùng chung.
- **Nguyên nhân:** chọn đơn giản cho đồ án chạy local.
- **Ảnh hưởng:** thấp khi chạy local; tăng khi mở ra mạng ngoài.
- **Đề xuất:** (chờ duyệt) escape `lastTimestamp`; đọc CORS từ env; ẩn nút demo khi build production; rút gọn thông báo health; cân nhắc cookie httpOnly nếu triển khai thật.
- **Ưu tiên:** thấp.

## AUD-014 — Chỉ chạy đúng với 1 worker, không có ràng buộc hay tài liệu vận hành
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §4.1)
- **Vị trí:** `backend/app/services/trip_state_service.py:183-207` (`TripStateStore`: `self._trips` nạp một lần lúc khởi động; `get_trip` :233 chỉ đọc bộ nhớ), `:220-231` (ghi toàn bộ JSON chuyến vào SQLite, không bao giờ đọc lại); `backend/logistics_ext/services/tracking/service.py:23` (`_route_locks` theo tiến trình); `backend/logistics_ext/core/ratelimit.py:11-13` (docstring tự ghi "1 tiến trình"), `:70-72`; `backend/logistics_ext/core/queue.py:7-10`; `docker/app.Dockerfile:50`, `start.ps1:113`, `start.sh:100` (uvicorn không `--workers`).
- **Hiện trạng:** (1) kho trạng thái chuyến là bộ nhớ đệm trong tiến trình: ghi qua (write-through) xuống `trips.db` nhưng mọi lần đọc dùng dict trong RAM; (2) `trip_lock`/`_route_locks` là `threading.Lock`; (3) `gps_limiter`/`login_limiter` là bộ đếm trong RAM; (4) hàng đợi thông báo là `queue.Queue` + 1 luồng nền; (5) `ExtDB` là một kết nối SQLite dùng chung có `RLock` (`core/db.py:253`), không đặt WAL hay `busy_timeout` (`git grep -n "journal_mode\|busy_timeout"` không có kết quả). Chỉ các docstring `ratelimit.py`/`queue.py` và `docs/architecture/target-architecture.md:55`, `module-dependencies.md:39` nhắc "1 tiến trình"; `README.md` và tài liệu chạy không nêu, không có `--workers` cũng không có cảnh báo.
- **Nguyên nhân:** thiết kế cho đồ án chạy 1 tiến trình; ràng buộc nằm rải rác trong comment, không thành quy tắc vận hành.
- **Ảnh hưởng:** nếu ai đó chạy `uvicorn --workers N` hoặc nhân bản container: mỗi worker có kho chuyến riêng nên `/monitor`, `/trips/{id}/status`, WebSocket trả dữ liệu lệch tùy worker nhận request; hai worker ghi cùng một chuyến thì dòng JSON bị ghi đè lẫn nhau (last-write-wins, không phát hiện); giới hạn đăng nhập/GPS nhân N lần; SQLite nhiều tiến trình ghi có thể báo "database is locked" (chưa thử). Hệ quả chưa tái hiện (chỉ đọc code, không chạy nhiều worker). Với cách chạy mặc định (1 worker) không ảnh hưởng.
- **Đề xuất:** (chờ duyệt) (a) ghi rõ trong README/`docker-compose.yml` "bắt buộc 1 worker" và lý do; (b) nếu cần mở rộng: chuyển kho chuyến sang đọc-từ-DB (hoặc Redis), bộ đếm và khóa dùng chung; WAL + `busy_timeout` cho SQLite; hoặc chuyển Postgres. Không làm (b) khi chưa có nhu cầu.
- **Ưu tiên:** trung bình (phần (a) rẻ, nên làm trước khi triển khai ngoài máy cá nhân).

## AUD-015 — Gọi OSRM đồng bộ khi đang giữ khóa DB toàn cục
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §4.2)
- **Vị trí:** `backend/logistics_ext/services/tracking/service.py:38-39` (`with db.tx(): sync_after_gps(...)`) → `:75` (`reopt.evaluate_and_maybe_suggest`) → `backend/logistics_ext/services/route_optimization/reopt_service.py:110-112` (`OsrmClient(... max_attempts=2, timeout_s=osrm_timeout_s(5.0))` + `matrices_from_osrm`); `backend/logistics_ext/services/route_optimization/routes_service.py:133,140` (`create_route`: `legacy.create_trip` → `planned_route` gọi OSRM nằm trong `with db.tx()`); `backend/logistics_ext/core/db.py:253,289-318` (`tx()` giữ `RLock` từ `BEGIN IMMEDIATE` đến `COMMIT`; `one/all/execute` cùng khóa này).
- **Hiện trạng:** `db.tx()` giữ khóa toàn cục của `ExtDB` suốt thân khối. Trong khối ghi nhận GPS, mỗi lần ping của tuyến còn ≥ 2 điểm chưa giao đều gọi OSRM `table` để đánh giá tính lại tuyến (`reopt_service.py:95-112`); chỉ nhánh lỗi OSRM được bắt (`:114-117`). Tương tự `create_route` gọi OSRM tính đường dự kiến trong giao dịch. Mặc định OSRM là máy chủ demo công cộng (`osm/routing/osrm_config.py:4-5`, docstring ghi "giới hạn lượt gọi và có thể chậm/ngừng"). Không đo thời gian thực (chưa kiểm dưới OSRM chậm).
- **Nguyên nhân:** `reopt` được nối vào luồng GPS (P0 12/2026) bên trong giao dịch đã mở sẵn; không tách "tính toán mạng" khỏi "ghi DB".
- **Ảnh hưởng:** khi OSRM chậm/treo, mỗi ping giữ khóa DB tối đa ~`max_attempts × timeout` (cấu hình là 2 × 5 s, chưa tính backoff) và mọi request khác của `/ext/api` cần DB (đăng nhập, `/monitor`, `/notifications`...) phải chờ — một OSRM chậm làm cả API mở rộng đứng hình. `ExtError`/lỗi OSRM nhanh (từ chối kết nối) thì không bị. Mức độ thực tế: chưa đo.
- **Đề xuất:** (chờ duyệt) lấy ma trận OSRM TRƯỚC `db.tx()` (hoặc chạy `evaluate_and_maybe_suggest` sau khi commit, như `after_commit`), `create_route` tính `planned_route` trước khi mở giao dịch; bổ sung test đo thời gian giữ khóa với OSRM giả chậm.
- **Ưu tiên:** trung bình (cao nếu demo dùng OSRM công cộng với nhiều xe).

## AUD-016 — `/ext/api/monitor` (poll 12 giây): N+1 truy vấn, không phân trang
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §4.3)
- **Vị trí:** `backend/logistics_ext/services/route_optimization/routes_service.py:338-341` (`monitor`), `:186-213` (`get_route`), `:160-183` (`simplify_linestring`); `backend/logistics_ext/api/monitoring.py:18-20`; `frontend/src/pages/HomeDashboardPage.jsx:353-357` (`refetchInterval: 12000`, chỉ staff/admin); `backend/app/services/trip_state_service.py:233-236` (`get_trip` trả `copy.deepcopy`).
- **Hiện trạng:** `monitor` lấy danh sách `route_id` (PLANNED/IN_PROGRESS) rồi gọi `get_route(db, id, with_trail=True)` cho từng tuyến; mỗi lần gọi chạy 4 truy vấn SQL (tuyến+shipper, các điểm dừng, cảnh báo mở, quỹ đạo GPS `LIMIT _TRAIL_LIMIT`) + 1 `deepcopy` toàn bộ chuyến (gồm `planned_geometry`, `remaining_geometry`) + 1 lần Douglas–Peucker thuần Python. Tổng 4N truy vấn mỗi lần poll, không có điều kiện `LIMIT`/phân trang, không cache chung giữa các tab. Số đo tổng hợp (không phải dữ liệu thật, đo bằng script ngoài repo): một hình học 3.000 điểm tốn ≈ 12 ms cho `simplify_linestring` và ≈ 2 ms cho `deepcopy` (hai hình học); 1.000 điểm ≈ 2 ms / 0,7 ms. Mỗi truy vấn đi qua `RLock` toàn cục của `ExtDB` (AUD-015) nên chen lẫn với giao dịch GPS.
- **Nguyên nhân:** `monitor` được tạo từ `get_route` có sẵn cho tuyến đơn, thêm tham số `with_trail`, không viết truy vấn gộp.
- **Ảnh hưởng:** chi phí mỗi lần poll tăng tuyến tính theo số tuyến đang chạy × số tab nhân viên mở; ước tính cho N = 50 tuyến, hình học 3.000 điểm: ≈ 0,7 s CPU + 200 truy vấn mỗi 12 s mỗi tab (suy ra từ số đo tổng hợp, chưa đo trên dữ liệu thật hay dưới tải). Quy mô đồ án (vài tuyến) không thấy.
- **Đề xuất:** (chờ duyệt) gộp truy vấn (`WHERE route_id IN (...)` cho stops/alerts/trail), không `deepcopy` cả chuyến khi chỉ đọc vài trường, `ETag`/cache ngắn (vd. 5 s) chung cho mọi tab, giới hạn số tuyến trả về; hoặc đẩy theo WebSocket như `/ws/trips`.
- **Ưu tiên:** trung bình-thấp (làm khi số tuyến vượt vài chục).

## AUD-017 — Hai hệ thống theo dõi chuyến chung một kho, hai cổng ghi, không đối soát
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §3.2). Liên quan nhưng khác AUD-006 (AUD-006: thiếu xác thực; ở đây: sai lệch dữ liệu giữa hai CSDL).
- **Vị trí:** `backend/app/api/v1/trips.py:153-178,209-213` (`POST /trips`, `POST /trips/{id}/reset`), `backend/app/api/v1/endpoints.py:321-338` (`POST /gps/ingest`); `backend/app/services/trip_state_service.py:290-309` (`reset_trip`); `backend/logistics_ext/services/tracking/service.py:45-60` (`sync_after_gps`: chỉ chuyển điểm `PENDING` → `COMPLETED` theo `resp.completed_stops`); `backend/logistics_ext/adapters/legacy_eta.py:72-79,91-157`; `frontend/src/services/trackingApi.js:2-17` (trang Theo dõi dùng `/api/v1`), `frontend/src/pages/HomeDashboardPage.jsx:353-357` (trang chủ dùng `/ext/api/monitor`).
- **Hiện trạng:** chuyến của tuyến mở rộng (`RT-<route_id>-…`) được tạo trong `trips.db` qua `legacy.create_trip` (`routes_service.py:140`) và nằm cùng kho `trip_state_service` với mọi chuyến `/api/v1` (`GET /api/v1/trips` liệt kê cả chúng; frontend `LiveTrackingPage.jsx:118-119` gọi `listTrips`). Có hai đường ghi vào cùng một chuyến: `/ext/api/routes/{id}/gps` (có đăng nhập, rate limit, cập nhật `route_stops`, `eta_logs`, `delay_alerts`, `gps_locations`, đơn → DELIVERED) và `/api/v1/gps/ingest|trips/{id}/reset` (không đăng nhập — AUD-006; chỉ sửa kho chuyến). `trips.db` và `logistics_ext.db` là hai file SQLite độc lập, không khóa ngoại, không giao dịch chung (`docs/architecture/data-flow.md:113-118` ghi nhận có chủ ý). `sync_after_gps` không bao giờ đưa `route_stops` từ `COMPLETED` về `PENDING`. Không có job đối soát (git grep `reconcile` trong `logistics_ext/` không có kết quả).
- **Nguyên nhân:** hệ ETA gốc có trước và vẫn mở cổng ghi riêng; phần mở rộng "chiếu" trạng thái chuyến sang bảng của nó chỉ ở lúc nhận GPS qua `/ext`.
- **Ảnh hưởng:** (suy ra từ đọc mã, chưa chạy kịch bản): `POST /api/v1/trips/{id}/reset` trên chuyến `RT-*` đưa mọi điểm của kho chuyến về `PENDING`, trong khi `route_stops` vẫn `COMPLETED` và đơn vẫn `DELIVERED` — hai CSDL lệch vĩnh viễn, đường còn lại/ETA tính trên điểm đã giao. `POST /api/v1/gps/ingest` làm điểm hoàn thành trong kho chuyến trước, bản mở rộng ghi `completed_at`/trạng thái đơn muộn tới lần ping `/ext` kế tiếp (hoặc không bao giờ nếu shipper không gửi tiếp). Mất/đổi file `trips.db` (`TRIP_DB_PATH`) trong khi `logistics_ext.db` còn: tuyến `IN_PROGRESS` trỏ tới `trip_id` không còn.
- **Đề xuất:** (chờ duyệt) chọn một chủ sở hữu: cổng ghi `/api/v1` từ chối chuyến có tiền tố `RT-` (hoặc yêu cầu đăng nhập — gộp với AUD-006); hoặc job đối soát `route_stops` ↔ kho chuyến khi khởi động; ghi rõ chủ sở hữu từng loại chuyến trong `docs/architecture/data-flow.md`.
- **Ưu tiên:** trung bình.

## AUD-018 — Tài liệu kiến trúc lệch thực tế sau Phase 4
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §2)
- **Vị trí:** `docs/architecture/data-flow.md:13-87` (đường dẫn `services/orders.py`, `routes.py`, `reopt.py`... và dòng 55,77,78 "VI PHẠM F-01"); `docs/architecture/backend-architecture.md:8,30,78` ("15 file `services/*.py` hiện tại (flat)", "3/15 file vi phạm F-01"), `:83-88` mục 5 coi dọn F-01 là việc sắp làm; `docs/architecture/target-architecture.md:31-34` (ánh xạ `services/accounts.py`...); `docs/architecture/module-dependencies.md:26` ("đường tắt hiện có ở F-01"); `docs/cau-truc-du-an.md:9,13,42` (`src/` "mô hình, đặc trưng, OSRM, lưu chuyến"; `services/` phẳng; "376 test gốc"; sơ đồ thiếu `osm/`, `ml/`, `docker/`); `docs/extension.md` bảng Phase 5, hàng "Tính đường" chỉ nêu `osm/routing/*`.
- **Hiện trạng:** đối chiếu với mã: `services/` đã tách 7 gói con (Phase 4, `docs/migration/progress.md`), F-01/F-02/F-03/F-04 đã dọn (Phase 3; `git grep` import `app`/`delay_risk_detector`/`trip_tracker`/`osm` trong `logistics_ext/` chỉ còn `adapters/legacy_eta.py` và `main.py:19`), nhưng các tài liệu trên vẫn mô tả cấu trúc cũ ở thì hiện tại. `backend/src` thực có `route_selector`, `multistop_optimizer`, `delay_risk_detector`, `trip_tracker`, `osrm_client`, `reopt_experiment` (không có mô hình/đặc trưng). Số test: 403 (`tests`) + 138 (`tests_ext`) theo evidence §2, không phải 376. `target-architecture.md:52` ghi "15 bảng", `core/db.py` có 19 `CREATE TABLE` (dòng 20-201). Bảng Phase 5 bỏ sót `backend/src/osrm_client.py` (AUD-019). Tài liệu phase-00/01 là ảnh chụp lịch sử, không tính.
- **Nguyên nhân:** Phase 4 (tách gói) và Phase 3 làm sau khi các tài liệu Phase 2 được viết, không cập nhật ngược.
- **Ảnh hưởng:** người đọc mới (kể cả hội đồng chấm) tìm file không có và tin còn vi phạm đã sửa. Không ảnh hưởng chạy.
- **Đề xuất:** (chờ duyệt, chỉ sửa tài liệu) thêm dòng "Trạng thái: đã áp dụng tới Phase 4 ngày 18/12/2026" hoặc cập nhật tên đường dẫn; sửa mô tả `src/`, số test, sơ đồ thư mục.
- **Ưu tiên:** thấp (làm trước khi nộp/bảo vệ).

## AUD-019 — Hai client OSRM ở runtime với chính sách khác nhau
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §3.3)
- **Vị trí:** `osm/routing/osrm_cache.py:59-75` + `osm/routing/route_service.py:44-47` + `osm/routing/candidate_routes.py:35,60` (thư viện `requests`, cache trong tiến trình, timeout 10–15 s; dùng bởi ETA `realtime_eta_service.py:39`, replay `trip_replay_service.py:19`, so sánh tuyến `osrm_adapter.py:6`); `backend/src/osrm_client.py:22-23,59-64,80-95,167-174` (`urllib`, `max_attempts`, `backoff_s`, không cache; dùng bởi multistop và reopt qua shim `app/services/osrm_client.py`); `osm/routing/matrix_service.py:26`, `remaining_route_service.py:21` (`requests`, chỉ `scripts/` gọi).
- **Hiện trạng:** hai đường runtime độc lập: (a) `osm/routing` — có cache LRU theo tọa độ làm tròn 4 chữ số (~11 m), không retry; (b) `src/osrm_client` — retry + backoff, không cache. Chung `OSRM_BASE_URL` (a: `osrm_config.py:14-16`; b: `osrm_client.py:29`) và biến timeout `OSRM_TIMEOUT_S` nhưng mặc định khác nhau (a: 10/15 s; b: 5 s trong reopt). Hai module `matrix_service`/`remaining_route_service` là bản thứ ba, chỉ script dùng.
- **Nguyên nhân:** `src/` (Người 4) và `osm/` (Người routing) viết độc lập rồi nối bằng `sys.path`/shim (AUD-007 cùng gốc).
- **Ảnh hưởng:** OSRM lỗi biểu hiện khác nhau theo tính năng (ETA im lặng chuyển sang đường dự phòng — AUD-010; reopt bỏ qua; multistop trả lỗi); lượt gọi tới máy chủ demo công cộng không được cache ở nhánh (b) nên dễ chạm giới hạn lượt gọi (chưa đo). Tài liệu chỉ nêu một client (AUD-018).
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ) ghi rõ trong `docs/extension.md` hai đường và biến môi trường chung; về lâu dài một client dùng chung. Không cấp bách.
- **Ưu tiên:** thấp.

## AUD-020 — Ranh giới adapter lỏng hơn mô tả; test kiến trúc hẹp; tác dụng phụ khi import
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §3.1)
- **Vị trí:** `backend/logistics_ext/adapters/legacy_eta.py:1-2` (docstring "Chỉ gọi hàm công khai"), `:39,45,61,74,164` (import trong hàm các handler HTTP `app.api.v1.trips`/`endpoints` và hàm riêng `_max_stops_per_trip`), `:91-157` (`mark_trip_stop`, `append_trip_stop`, `reorder_trip_stops` sửa trực tiếp `trip["stops"]`/`trip["status"]`); `backend/tests_ext/test_architecture_rules.py:19,22` (`_FORBIDDEN_ROOTS = ("app","osm","delay_risk_detector","trip_tracker")`, chỉ quét `logistics_ext/services`); `backend/logistics_ext/main.py:19,80-82` (`app.include_router`, `app.mount`, `bootstrap_*()` chạy ngay khi import module).
- **Hiện trạng:** (1) adapter không chỉ "cầu nối": gọi hàm endpoint FastAPI của `app` (ném `HTTPException` rồi phải dịch sang `ExtError`, `:49-50,64-65,78-79`), gọi hàm tiền tố `_` (private), và chứa logic nghiệp vụ biến đổi cấu trúc dict nội bộ của hệ cũ (đánh dấu điểm, thêm điểm, sắp lại, vô hiệu ETA) — nếu `app` đổi cấu trúc `trip["stops"]` thì phải sửa ở đây (tập trung một file, đúng ý đồ, nhưng lớn hơn mô tả). (2) Test kiến trúc chỉ cấm 4 gốc tên: `eta_model`, `route_selector`, `multistop_optimizer`, `osrm_client` (tên trần từ `src/`) không bị cấm, `api/`, `core/`, `ml/`, `schemas/` không được quét; `docs/architecture/module-dependencies.md` mục 3 nói quy tắc áp cho "services". Hiện không có vi phạm thật (`git grep` kiểm). (3) `from logistics_ext.main import ...` tạo/mở DB và tạo tài khoản từ biến môi trường ngay lúc import (`main.py:82-84`), và đổi đối tượng `app` toàn cục của hệ gốc (thêm router, mount `/ext`, mount `/` bắt mọi đường dẫn khi có `frontend/dist`).
- **Nguyên nhân:** tối thiểu hóa chỉnh sửa vùng bảo vệ nên đẩy mọi chỗ "dính" sang một file; quy tắc kiểm tự động viết cho đúng 3 vi phạm F-01.
- **Ảnh hưởng:** thấp: vi phạm mới ngoài `services/` (vd. `api/` import `route_selector`) sẽ không bị test bắt; test/công cụ import `logistics_ext.main` có tác dụng phụ ghi DB nếu đặt `EXT_ADMIN_*` (cũng liên quan cách điều tra AUD-005). Chưa thấy lỗi thật.
- **Đề xuất:** (chờ duyệt) mở rộng `_FORBIDDEN_ROOTS` (+ `eta_model`, `route_selector`, `multistop_optimizer`, `osrm_client`) và quét cả `api/`, `ml/`; chuyển `bootstrap_*()` vào sự kiện `startup`; sửa docstring adapter cho đúng thực tế.
- **Ưu tiên:** thấp.
