# Báo cáo nghiệp vụ (mục C) — Lần #1, 18/12/2026

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Phạm vi: 11 nghiệp vụ logistics của đề tài (giao hàng đô thị TP.HCM: dự báo thời gian giao và cảnh báo trễ). Cách kiểm: đọc mã (`backend/app`, `backend/src`, `backend/logistics_ext`, `frontend`) + đọc test hiện có + chạy `pytest tests_ext -c pytest_ext.ini` (138 passed, 61,8 s) + các "thăm dò" tạm (test viết ngoài repo ở `/tmp`, dùng fixture của `tests_ext`, OSRM tắt, DB `:memory:`; không ghi vào repo). Chi tiết từng vấn đề ở `ISSUES.md`; báo cáo chỉ dẫn mã. Vấn đề đã có (AUD-001..020, F-xx) dẫn lại, không tính mới. Đánh giá "thiếu chức năng" thuộc báo cáo sau (feature gap); ở đây chỉ xét **đúng/sai nghiệp vụ và tích hợp**.

**Lưu ý dữ liệu:** mọi con số độ chính xác ETA/cảnh báo trễ trong `docs/danh_gia_ml_dl.md` (§3, §5.5, §6.3, §7.4) đo trên GPS **mô phỏng** (`gps_data/simulated`, `is_simulated=1`) và ở chế độ ETA dự phòng (OSRM tắt), nhãn thời gian đường là của bản đồ (`label_type` map_api_forecast/live/estimate), không phải GPS xe thật (evidence §5.1). Tài liệu tự nói "muốn biết số thật vẫn cần GPS xe thật". Mọi hành vi dưới đây được test chứng minh trên dữ liệu tổng hợp.

## Tóm tắt
| # | Nghiệp vụ | Đánh giá | Vấn đề |
|---|---|---|---|
| 1 | Transportation Management | Luồng đúng, thiếu thao tác điều phối khi sự cố; race khi giao việc | AUD-021, 027 |
| 2 | Fleet Management | Ràng buộc có nhưng dễ bị bỏ qua | AUD-025 |
| 3 | Multi-stop Logistics | Đúng với ≤ 5 điểm; > 5 điểm chỉ giữ thứ tự nhập | AUD-024 |
| 4 | Route Optimization | Đề xuất có người duyệt (tốt); phạm vi hẹp; chưa nối UI | AUD-024, 023 |
| 5 | ETA Prediction | Chặt chẽ, có giải thích/độ tin cậy; kiểm trên mô phỏng; định nghĩa "trễ" lệch | AUD-023, 001, 010 |
| 6 | GPS Tracking | Lọc nhiễu tốt; "tới nơi = đã giao" sai nghiệp vụ | AUD-022, 006 |
| 7 | Traffic Integration | Không có giao thông trực tiếp; trang giao thông 100% mô phỏng | AUD-026 |
| 8 | Order Management | Vòng đời chặt, kiểm tra tốt; không có đường lui | AUD-021 |
| 9 | Delivery Management | Thất bại xử lý đúng; hoàn tất giao tự động sai | AUD-022, 021 |
| 10 | Exception Management | Chỉ ghi nhận + báo; không nối vào luồng | AUD-028, 021 |
| 11 | Real-time Monitoring | Giám sát đủ cho điều phối; cảnh báo muộn; chi phí | AUD-023, 016 |

Mới: 8 vấn đề (AUD-021..028): 2 HIGH, 5 MEDIUM, 1 LOW. Không CRITICAL (không mất dữ liệu/bảo mật mới; AUD-006 vẫn là vấn đề bảo mật của tầng GPS).

## Máy trạng thái chính (đọc từ mã)
- **Đơn** (`services/shared/lifecycle.py:15-21`): `NEW → CONFIRMED → ASSIGNED → IN_DELIVERY → {DELIVERED | FAILED}`; hủy được ở `NEW/CONFIRMED/ASSIGNED`. `DELIVERED/FAILED/CANCELLED` là trạng thái cuối. Mọi đổi trạng thái đi qua `set_order_status` (ghi `delivery_progress`).
- **Tuyến**: `PLANNED → IN_PROGRESS → COMPLETED`, hoặc `PLANNED → CANCELLED` (khi điểm cuối bị hủy: `orders_service.py:152-166`, `cancel_assigned_stop`). Không có `CANCELLED` cho tuyến đang chạy (AUD-021).
- **Điểm dừng** (`route_stops.status`): `PENDING → COMPLETED | FAILED | CANCELLED`. **Shipper**: `AVAILABLE ⇄ BUSY`. **Xe**: `ACTIVE/MAINTENANCE/…`.
- Test ghim đúng luồng chính: `test_ext_flow.py` (`full_delivery_flow:275`, `cancel_rules:210`, `cancel_assigned_order_before_and_after_start:454`, `failed_delivery:419`, `all_stops_failed_completes_route:443`). Không có test cho: kẹt `IN_DELIVERY`, chuyển trạng thái bất hợp lệ cho từng cặp (chỉ vài cặp), race.

## 1. Transportation Management
- **Luồng thực:** `POST /ext/api/routes` (`api/routes.py:19`, STAFF) → `routes_service.create_route` (`:93`) → kiểm shipper `AVAILABLE`, đơn `CONFIRMED`, tải, vùng cấm (`:102-117`) → `legacy.optimize_sequence` (OSRM, `:121`) → trong `db.tx()` (`:133`): `INSERT routes/route_stops`, `legacy.create_trip` (tạo chuyến ở kho `trips.db` của hệ ETA), `set_order_status ASSIGNED`, shipper `BUSY`, thông báo + audit. Lỗi → hủy chuyến mồ côi (`:150-153`, tốt, có test `:484`). Shipper `start` (`:243`) → mọi điểm `PENDING` → `IN_DELIVERY`, báo khách.
- **Đúng:** idempotent theo trạng thái đơn (đơn đã gán bị 409), trùng đơn/rỗng/quá số điểm bị chặn, hậu tố ngẫu nhiên trip_id.
- **Sai/rủi ro:** (a) kiểm điều kiện ngoài giao dịch → một shipper có 2 tuyến khi hai nhân viên gán cùng lúc (đã tái hiện): **AUD-027**. (b) không có thao tác nhân viên để ngắt/đổi tuyến đang chạy: **AUD-021**. (c) tối ưu tính `deadline_s` so với giờ **tạo** tuyến (`legacy_eta.py:171`) nhưng xe chỉ xuất phát khi shipper bấm start — lệch thời điểm (chưa đo mức ảnh hưởng, ghi nhận).
- **Liên kết:** Order (đọc/ghi trạng thái), Fleet (tải, vùng cấm, `BUSY`), Route Optimization (thứ tự), ETA (`create_trip`), Monitoring (`monitor`).
- **Hỗ trợ quyết định:** nhân viên thấy shipper nào `AVAILABLE`, workload (`shipper_profile_service.py:78`, `shipper_workload`), lỗi 422/409 giải thích rõ lý do không giao được. Thiếu: gợi ý shipper phù hợp (khoảng cách/tải) — gap, thuộc báo cáo sau.

## 2. Fleet Management
- **Luồng thực:** `/ext/api/vehicles*`, `/restricted-zones*`, `/shippers*` → `vehicles_service`, `zones_service`, `shipper_profile_service` → bảng `vehicles` (biển số, loại, `capacity_kg`, trạng thái, `assigned_shipper_id` UNIQUE), `restricted_zones`, `shippers`.
- **Đúng:** biển số duy nhất (`vehicles_service.py:28`), 1 xe ↔ 1 shipper, chỉ gán xe `ACTIVE`, xoá xe đang gán bị chặn; duyệt/khóa shipper; tải trọng và vùng cấm được áp lúc tạo tuyến/thêm đơn/simulation (`_check_capacity`, `_check_restricted_zones`) và có test (`test_fleet_and_shippers.py:94,111`, `test_regression.py:45`).
- **Sai/rủi ro (AUD-025):** ràng buộc bỏ qua khi shipper chưa gán xe, xe không khai tải hoặc đơn không khai cân (mặc định 0); xe `MAINTENANCE` vẫn nhận tuyến mới; vùng cấm không có khung giờ và chỉ kiểm điểm đầu/cuối, không kiểm đường đi. Hai khái niệm xe: `shippers.vehicle_id` (tự khai, dùng làm `device_id` của hệ ETA) và `vehicles` (quản lý) không đồng bộ.
- **Khóa shipper đang giao** không xử lý tuyến của họ: AUD-021.
- **Liên kết:** Transportation (điều kiện nhận việc), Exception (xe hỏng → `MAINTENANCE`, `exceptions_service.py:80`), Route Optimization (vùng cấm trong simulation).
- **Hỗ trợ quyết định:** danh sách xe/shipper/tình trạng/workload. Không có báo cáo sử dụng xe, bảo trì định kỳ (gap).

## 3. Multi-stop Logistics
- **Luồng thực:** (a) `POST /api/v1/routes/multistop` (`endpoints.py:65`) → `optimize_with_osrm` (`backend/src/multistop_optimizer.py`, vét cạn hoán vị, `MAX_STOPS = 5`) → OSRM lỗi thì ma trận Haversine ở 25 km/h (`endpoints.py:137-193`, nhãn `source=FALLBACK_HAVERSINE`); (b) tuyến nhiều điểm của lớp mở rộng: `create_route` ở trên; (c) nhiều xe: `POST /routes/multi-vehicle` → `vrp_service.plan_multi_vehicle_routes` (sweep quanh kho, chia nhóm, mỗi nhóm gọi `create_route`).
- **Đúng:** hạn giao, thời gian dừng, `late` cho từng điểm (`OptimizedStopItem`), dự phòng khi OSRM chết, nhóm lỗi không hủy nhóm khác (`vrp_service.py:91-96`, test `test_vrp.py:89`), đơn dư giữ `CONFIRMED` và báo lại.
- **Sai/rủi ro:** tuyến > 5 điểm không được tối ưu và không bao giờ tính lại (**AUD-024**); sweep bỏ qua hạn giao/tải khi chia nhóm (tải chỉ kiểm sau khi chia, nhóm quá tải bị loại thay vì cân lại) — là giới hạn thiết kế đã ghi trong docstring `vrp_service.py:1-13`, không tính vấn đề riêng.
- **Liên kết:** Route Optimization, ETA (`stop_etas` cho từng điểm), Fleet (tải/vùng).
- **Hỗ trợ quyết định:** React trang `MultiStopPage` + `MultiVehicleRoutingPage` cho thấy thứ tự, `late`, tổng thời gian (evidence §4.1).

## 4. Route Optimization
- **Luồng thực:** (1) tối ưu ban đầu: `create_route(optimize=true)` / `/routes/multistop`; (2) tính lại: mỗi lần nhận GPS, `tracking/service.py:72-77` → `reopt_service.evaluate_and_maybe_suggest` (`:89`): ma trận OSRM từ vị trí xe → `assess` (rủi ro từng đơn) → `decide_reoptimization` (late/at_risk/off_route; chặn nếu > 5 điểm, ít hơn 2 điểm đảo được, mới tính < 300 s) → `replan(locked_first)` → lưu `reopt_suggestions` (chỉ 1 PENDING/tuyến, `:155-174`) + báo nhân viên; nhân viên duyệt → `apply_stop_sequence` đổi cả `route_stops` lẫn `trip["stops"]` (`routes_service.py:64-90`, `legacy_eta.reorder_trip_stops`); (3) trigger thủ công: xe hỏng, thêm đơn (`forced_trigger`); (4) what-if `simulate`/`simulate/apply`.
- **Đúng (điểm tốt):** không tự đổi tuyến đang chạy, người duyệt quyết định (có chủ đích, `reopt_service.py:14-17`); khóa điểm kế tiếp (xe đã hướng tới); chống chồng đề xuất; so với thứ tự cũ cần cải thiện tối thiểu (`REOPT_MIN_IMPROVEMENT_S = 60`); áp thứ tự kiểm tập điểm còn chờ khớp, nếu khác → 409 (`routes_service.py:80-81`); OSRM lỗi không chặn GPS (test `:655`); lệch tuyến, xe hỏng, đơn mới đều có test (`:668,737,970`).
- **Sai/rủi ro:** > 5 điểm không tối ưu/không tính lại (**AUD-024**); `service_s = 0` và ngưỡng đệm khác trong đánh giá (**AUD-023**); không có tín hiệu nếu `replan` không tìm được thứ tự tốt hơn (người điều phối không biết vẫn trễ); tham số `REOPT_*` là giá trị "minh hoạ" (`config.py:10-12`), chưa hiệu chỉnh bằng dữ liệu thật. Phần chọn tuyến `route_selector` có hai bản: AUD-007 (đã biết).
- **Liên kết:** ETA, GPS (kích hoạt), Exception (forced), Order/Transportation (đổi `route_stops`), Notification.
- **Hỗ trợ quyết định:** có API (`/reopt-suggestions`, approve/reject) nhưng **không có UI nào gọi** (React lẫn UI tĩnh; evidence §4.2; `grep reopt` trong `frontend/src` và `logistics_ext/web` không có kết quả): nhân viên nhận thông báo "Có đề xuất tính lại" nhưng chỉ duyệt được bằng API. Thuộc phần gap/tích hợp UI, nêu để báo cáo sau.

## 5. ETA Prediction
- **Luồng thực:** `POST /api/v1/gps/ingest` (`endpoints.py:327`) hoặc `POST /ext/api/routes/{id}/gps` → `trip_state_service.process_gps_ping` (lọc, đánh dấu tới nơi) → `calculate_realtime_eta_and_risk` (`realtime_eta_service.py:213`): OSRM đường còn lại → mô hình ML `route_eta_model` (hệ số kẹt xe theo giờ) → cộng phạt xe chậm 4 phút (< 10 km/h), thời gian giao ở điểm hiện tại và các điểm giữa (`service_s`) → `stop_etas` từng điểm + `delay_risk` + `eta_explanation` (nguồn, độ tin cậy, khoảng ETA, hệ số kẹp) → `update_live_eta`. OSRM lỗi: Haversine ×1,3 ở 25 km/h, hoặc nhịp thực của chuyến (`observed_fallback_speed_kmh`, AUD-001).
- **Đúng:** hạn giao thật so với ETA; không hạn thì ngưỡng 20/30 phút; xe đang đứng giao hàng cộng phần còn lại; đổi kế hoạch → `eta_stale`, bỏ `stop_etas` cũ (`legacy_eta.py:82-88`, `_invalidate_live_eta`); nhãn độ tin cậy `low/medium/high`; khoảng ETA từ MAE đo (nhân hệ số "minh hoạ" 1,0/2,5/4,0, `CONFIDENCE_SPREAD_MULTIPLIER` — ghi rõ là giả định, `realtime_eta_service.py:56-63`). Có 403 test backend `tests` (nguồn: `audit/evidence/2026-12-18.md` §2) gồm `test_stop_etas.py`, `test_service_time_eta.py`, `test_fallback_pace.py`.
- **Sai/rủi ro:** (a) `delay_risk` chính là của **điểm kế tiếp**; cảnh báo cũng chỉ cho điểm đó, `delay_risk` điểm sau (đã tính trong `stop_etas`) không thành cảnh báo; ngưỡng đệm 5 phút ở đây, 10 phút ở reopt; "giờ đến" vs "giờ giao xong" lệch — **AUD-023**. (b) Cảnh báo phát ra cả khi nguồn là dự phòng độ tin cậy `low` (`alerts_service.py` không xét `confidence`); mức độ ảnh hưởng chưa đo. (c) Lỗi mô hình bị nuốt và trả cờ "an toàn": AUD-010 (đã biết). (d) Nhịp dự phòng không tính điểm thất bại: AUD-001 (đã biết). (e) Toàn bộ độ chính xác (MAE 1,02–1,14 phút trên 326 mẫu time-split) là trên nhãn bản đồ/mô phỏng, không phải đường thật.
- **Liên kết:** GPS (đầu vào), Traffic (hệ số theo giờ — không phải giao thông trực tiếp, AUD-026), Delivery (hạn giao, `service_s`), Alerts/Reopt (đầu ra), Monitoring.
- **Hỗ trợ quyết định:** ETA từng điểm kèm độ tin cậy và khoảng, hiển thị trên bản đồ đội xe (`fleetView.js:24-39`).

## 6. GPS Tracking
- **Luồng thực:** shipper app → `POST /ext/api/routes/{id}/gps` (`api/routes.py:57`, rate limit `gps_limiter`, `Idempotency-Key`) → `tracking.record_gps` (`:26`; khóa theo tuyến) → `legacy.ingest_gps` (kiểm tra đồng hồ ≤ +5 phút, trùng/cũ, lọc 0,0 và nhảy vị trí > 130 km/h, tái neo sau 3 điểm nhất quán; `trip_state_service.py:103-128`) → `db.tx()` → `sync_after_gps`: `gps_locations`, `route_stops` + đơn `DELIVERED`, `eta_logs`, cảnh báo, reopt. Frontend trang Theo dõi gọi `POST /api/v1/gps/ingest` trực tiếp (không đăng nhập: AUD-006, và hai cổng ghi: AUD-017).
- **Đúng:** bỏ điểm sai không làm hỏng chuyến, thứ tự thời gian được ép (409/422), quy ước giờ VN cho timestamp không múi giờ; lọc GPS đo trên kịch bản mô phỏng S06 (docs §5.2: giao sớm giả 9 → 4/116, MAE ETA 19,44 → 3,63 phút — mô phỏng); lịch sử GPS được lưu để vẽ vệt đường đi và làm đặc trưng cho mô hình rủi ro (`_gps_history_features`).
- **Sai nghiệp vụ:** "xe tới ≤ 150 m = đã giao" (**AUD-022**). Backend không phát hiện mất tín hiệu: không có kiểm tra "lần cuối > N phút" (grep `last_timestamp` trong `logistics_ext` chỉ để hiển thị); chỉ frontend đổi màu xe thành `IDLE` sau 15 phút (`mapConfig.js:114-123`), không cảnh báo; chỉ có sự cố `GPS_LOST` do người báo (AUD-028). Điểm GPS bị lọc không được lưu (không có dấu vết gián đoạn). `gps_locations` không có chính sách xóa/giới hạn (chưa đo mức tăng).
- **Liên kết:** ETA, Order/Delivery (tự động `DELIVERED`), Alerts/Reopt, Monitoring (`/monitor` + WebSocket).
- **Hỗ trợ quyết định:** vị trí/vệt xe, lần cập nhật cuối ("Cập nhật: …" trong popup). Thiếu cờ/cảnh báo "mất tín hiệu" ở backend; chỉ có heuristic `IDLE` sau 15 phút ở bản đồ đội xe React (`mapConfig.js:114-123`).
- **Chỉ kiểm bằng mô phỏng:** toàn bộ test GPS dùng điểm tổng hợp; `trips.py:119` mặc định `simulated: true` cho phát lại; chưa có GPS thật.

## 7. Traffic Integration
- **Luồng thực:** (1) `GET /api/v1/traffic/summary` (`endpoints.py:227`) đọc `data/traffic_observations.csv` bằng pandas, lọc `observation_level == 'segment'`, gộp theo đoạn/khung giờ → trang `TrafficDashboard`. (2) Trong ETA: hệ số kẹt xe do mô hình học từ `data/trips_history.csv` (thời gian dự báo/đo trực tiếp của bản đồ TomTom/Google trên 3 tuyến R1–R3; `label_type` ≠ `measured`) tính theo giờ; ngoài ra chỉ phạt cố định 4 phút khi xe chạy < 10 km/h. (3) Thu thập TomTom: chỉ script ngoại tuyến (`scripts/collect_tomtom_live`, huấn luyện); không có lời gọi giao thông trực tiếp ở runtime (grep `tomtom` trong `backend/app`, `logistics_ext` rỗng).
- **Sai/rủi ro (AUD-026):** mọi 2.964 dòng cấp đoạn đều `is_simulated=1`/`data_source=simulated`; API không trả cờ này, trang ghi "Nguồn dữ liệu: TRAFFIC_OBSERVATIONS_CSV" — người xem dễ coi là số thật. Tên "Traffic Integration" nói quá so với thực tế (không tích hợp nguồn trực tiếp).
- **Liên kết:** ETA (hệ số theo giờ), Route Compare (`/routes/compare` dùng cùng mô hình).
- **Hỗ trợ quyết định:** xem tốc độ trung bình theo đoạn/khung giờ (mô phỏng) — giá trị trình diễn, không dùng để điều phối thật.

## 8. Order Management
- **Luồng thực:** `POST /ext/api/orders` (khách, hỗ trợ `Idempotency-Key`, `api/orders.py:18`) → `orders_service.create_order` (`:34`): hạn phải ở tương lai (`:14-23`), toạ độ qua `geo_quality` (chặn mặt nước/ngoài lãnh thổ), địa chỉ mặc định từ hồ sơ; `confirm` (nhân viên), `PUT` sửa (khách khi `NEW`, nhân viên trước khi gán), `cancel` (khách khi `NEW/CONFIRMED`, nhân viên tới trước khi tuyến chạy; `cancel_assigned_stop` hoàn tác điểm, huỷ tuyến rỗng, trả shipper). Xem theo vai trò (`can_view_order`), lịch sử `delivery_progress`.
- **Đúng:** bảng chuyển trạng thái chặt, mọi đường đi qua một hàm, kiểm quyền sở hữu, idempotency chống đơn trùng, kiểm toạ độ bằng bản đồ (docs §5.4: phát hiện lỗi nhập liệu 0% → 100%, đo trên bản đồ OpenGIS cục bộ); test tốt (`test_ext_flow.py:174-236,454-474`, `test_stability.py:94-123`).
- **Sai/rủi ro:** không có đường lui khi đơn đã giao đi (**AUD-021**); `FAILED` là trạng thái cuối, không có giao lại/hoàn kho (gap). Hạn giao chỉ là "hạn chót" (không có cửa sổ giờ nhận); `deadline` không xoá/đặt lại được qua `PUT` (`COALESCE`). Khách không xem được ETA của đơn mình (`get_order` chỉ trả `route_id/seq/stop_status`, `orders_service.py:73-76`) — gap.
- **Liên kết:** Transportation (CONFIRMED → ASSIGNED), Delivery (IN_DELIVERY…), Notification (xác nhận/hủy/giao).
- **Hỗ trợ quyết định:** nhân viên lọc đơn theo trạng thái (`api/orders.py:34`, `orders_service.py:93-100`) và thấy lịch sử chuyển trạng thái, tuyến/thứ tự giao của từng đơn (`get_order` `:62-77`: `delivery_progress`, `route_id/seq/stop_status`); chỉ đơn `CONFIRMED` mới được đưa vào tuyến (`routes_service.py:113`), nên danh sách `CONFIRMED` là hàng đợi điều phối. Hạn giao (`deadline`) lưu theo đơn và đi vào tối ưu/ETA. Thiếu: sắp theo độ khẩn (hạn) hay gom theo khu vực, tổng hợp số đơn theo trạng thái (gap).

## 9. Delivery Management
- **Luồng thực:** `start` → `GPS` (tự đánh dấu `COMPLETED`/`DELIVERED`, thông báo khách) hoặc `POST /routes/{id}/orders/{oid}/fail` (shipper; `fail_stop` `:265`: điểm `FAILED`, đơn `FAILED`, đóng cảnh báo, `mark_trip_stop`, báo nhân viên + khách, tự `COMPLETED` tuyến khi hết điểm `PENDING` và trả shipper `AVAILABLE`, `:257-262`).
- **Đúng:** chỉ shipper sở hữu mới báo; không báo hai lần (409); điểm thất bại rời khỏi ETA/đường còn lại; tuyến hoàn tất khi mọi điểm có kết quả; test đủ (`test_ext_flow.py:419-452`).
- **Sai:** hoàn tất giao tự động theo vị trí và không sửa được (**AUD-022**); giao thất bại không kích hoạt tính lại (vì `fail_stop` không gọi reopt, chỉ vô hiệu ETA đến GPS kế tiếp); không có bằng chứng giao, không có lý do chuẩn (lý do tự do); đơn thất bại không có bước xử lý tiếp (giao lại/hoàn) — gap; mốc `completed_at` hai nơi khác nguồn thời gian.
- **Liên kết:** Order, GPS, Exception, Notification, Monitoring.
- **Hỗ trợ quyết định:** nhân viên được thông báo thất bại kèm lý do; khách được báo.

## 10. Exception Management
- **Luồng thực:** `POST /ext/api/routes/{id}/exceptions` (shipper sở hữu hoặc nhân viên; `exceptions_service.py:49`) → ghi `exceptions`, `notify_staff`, `audit`; `VEHICLE_BREAKDOWN` → xe `MAINTENANCE` + (nếu tuyến đang chạy) đánh giá tính lại ép buộc (`forced_trigger`); `GET /exceptions`, `POST /exceptions/{id}/resolve`. Cảnh báo trễ là cơ chế riêng (`delay_alerts`), khử trùng theo mức (`alerts_service.py:34-36`: cùng mức không báo lại; đổi mức thì đóng cũ mở mới; hoàn tất giao đóng cảnh báo — test `test_ext_flow.py:332`).
- **Đúng:** 7 loại sự cố, kiểm quyền, kiểm tuyến/đơn hợp lệ, audit, không chặn ghi nhận khi reopt lỗi; khử trùng cảnh báo trễ tốt.
- **Sai/rủi ro:** sự cố chỉ ghi + báo; không đổi trạng thái đơn/tuyến, `resolve` không hoàn trả xe, không chống báo trùng, hai luồng song song với `fail_stop`, không phát hiện mất GPS tự động (**AUD-028**); sự cố xe hỏng không đưa được đơn sang xe khác (**AUD-021**); cảnh báo "chập chờn" `on_time ↔ at_risk` mở/đóng liên tục và báo mới mỗi lần (không có độ trễ chống rung, chưa đo tần suất, từ đọc mã `alerts_service.py:26-44`).
- **Liên kết:** Fleet (xe hỏng), Route Optimization (forced reopt), Delivery (fail), Notification, Audit.
- **Hỗ trợ quyết định:** có nhật ký sự cố và audit-log; không có UI (evidence §4.2: không client nào gọi `/exceptions*`, `/audit-log`).

## 11. Real-time Monitoring
- **Luồng thực:** (a) `GET /ext/api/monitor` (`api/monitoring.py:19`, STAFF, poll 12 s ở `HomeDashboardPage.jsx`) → `routes_service.monitor` → mỗi tuyến `PLANNED/IN_PROGRESS` `get_route(with_trail=True)` (trạng thái sống từ kho chuyến, hình học đã đơn giản hóa, vệt GPS 40 điểm, cảnh báo mở). (b) `WS /ext/api/ws/trips/{id}` đẩy trạng thái chuyến mỗi 2 s khi đổi (không đăng nhập: AUD-006). (c) `GET /alerts`, `GET /notifications`.
- **Đúng:** tách "đang tính lại" (`eta_stale`) với số liệu cũ; chỉ gửi WS khi đổi; test `monitor_shows_live_eta:368`, `plan_change_invalidates…:383`, `monitor_includes_gps_trail:401`.
- **Rủi ro:** chi phí poll (AUD-016, đã biết); chỉ 1 worker (AUD-014); cảnh báo muộn cho điểm sau (**AUD-023**); không có cờ mất tín hiệu GPS ở backend; frontend chỉ suy luận `IDLE` khi lần GPS cuối > 15 phút (`frontend/src/config/mapConfig.js:114-123`, `resolveVehicleStatus`, dùng ở `FleetVehicleMarkers.js:93,170`) — chỉ là màu/biểu tượng trên bản đồ đội xe, không sinh cảnh báo hay thông báo, không phân biệt mất GPS với xe dừng (AUD-028); React dashboard không có danh sách cảnh báo trễ riêng (chỉ UI tĩnh gọi `/alerts`, evidence §4.2).
- **Liên kết:** tất cả (đọc), đặc biệt GPS/ETA/Alerts.
- **Hỗ trợ quyết định:** bản đồ đội xe với ETA từng điểm, rủi ro, thông báo cho nhân viên; thiếu: KPI tổng hợp (đúng giờ/thất bại theo ngày), lịch sử cảnh báo theo tuyến (gap).

## Vấn đề mới (chỉ dẫn)
| Mã | Mức | Tóm tắt | Nghiệp vụ |
|---|---|---|---|
| AUD-021 | HIGH | Đơn `IN_DELIVERY` kẹt khi xe hỏng/shipper bị khóa: không đổi ngược, không hủy/gán lại tuyến | 1, 8, 9, 10 |
| AUD-022 | HIGH | Ngang qua ≤ 150 m (1 ping) = `DELIVERED`, báo khách, không sửa được | 6, 9 |
| AUD-023 | MEDIUM | Cảnh báo chỉ điểm kế tiếp; ngưỡng 5/10 phút và định nghĩa giao lệch nhau | 5, 11 |
| AUD-024 | MEDIUM | > 5 điểm không tối ưu (im lặng) và không tính lại | 3, 4 |
| AUD-025 | MEDIUM | Tải/vùng cấm bị bỏ qua khi thiếu dữ liệu; xe `MAINTENANCE` vẫn nhận tuyến | 2 |
| AUD-026 | MEDIUM | Trang giao thông 100% mô phỏng không gắn nhãn; ETA không dùng giao thông trực tiếp | 7 |
| AUD-027 | MEDIUM | Kiểm ngoài giao dịch: 1 shipper 2 tuyến (đã tái hiện) | 1 |
| AUD-028 | LOW | Sự cố: báo trùng, không nối với giao thất bại, không phát hiện mất GPS | 10 |

## Đã biết, chỉ dẫn lại
AUD-001 (nhịp dự phòng bỏ điểm thất bại), AUD-006/017 (cổng ghi GPS không xác thực, hai hệ không đối soát), AUD-007 (hai `route_selector`), AUD-010 (nuốt lỗi ETA/OSRM), AUD-014/015/016 (1 worker, OSRM trong khóa DB, `/monitor` N+1), AUD-019 (hai client OSRM), AUD-004 (dữ liệu mô phỏng nằm trên sông; điểm giao thật được chặn bởi `geo_quality`).

## Điều chưa kiểm
- Hành vi với GPS và OSRM thật (mọi thăm dò dùng OSRM tắt/dự phòng, GPS tổng hợp). Mã các thăm dò: `probes/` (xem `probes/README.md`).
- Race giữa `fail_stop` và GPS trên cùng điểm (suy từ mã: có thể làm GPS ping nhận 409 và rollback; chưa chạy tái hiện).
- Mức tăng của `gps_locations`/`eta_logs`/`delivery_progress` theo thời gian (không có chính sách giữ/xóa).
- Tần suất cảnh báo chập chờn trên dữ liệu thật.
- UI React cho `confirm`/`start`/`fail` (khách/shipper dùng UI tĩnh `logistics_ext/web/`); không mở giao diện để kiểm hành vi người dùng.
