# Báo cáo dữ liệu & tích hợp (mục E) — Lần #1, 18/12/2026

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Phạm vi: (1) chất lượng/nhất quán `data/`, `gps_data/`; (2) luồng frontend ↔ backend ↔ DB và hợp đồng ngầm; (3) dịch vụ ngoài và hành vi khi chúng sập; (4) nơi dữ liệu mô phỏng thay dữ liệu thật lúc chạy. Cách làm: pandas đọc trong bộ nhớ (không ghi vào repo), đọc mã, grep cả `backend/app`+`backend/src`, `backend/logistics_ext`, `frontend/src`. Số liệu nền (kiểm thử, bản đồ endpoint, kho dữ liệu mô phỏng) lấy từ `evidence/2026-12-18.md` §2-§5, không đo lại. Chi tiết vấn đề mới ở `ISSUES.md` (AUD-035..039). Không chạy script nào ghi file; không gọi mạng ra dịch vụ ngoài (sandbox chặn `router.project-osrm.org`, `maps.opengis.vn` — xác nhận bằng một lần `curl`, HTTP 403 từ proxy).

**Kết luận ngắn:** cờ nguồn (`is_simulated`, `data_source`, `label_type`) nhất quán và trung thực trong mọi file kiểm; không có null/trùng/tọa độ sai trong các bảng chính; mâu thuẫn nằm ở **ý nghĩa của nhãn** (toàn ước tính bản đồ, 0 dòng đo thật), **hồ sơ dữ liệu cũ** (AUD-035) và **các điểm phụ thuộc dịch vụ công cộng** (AUD-036/037). Không phát hiện vấn đề CRITICAL/HIGH mới ở mục này.

## 1. Chất lượng & nhất quán dữ liệu

### 1.1 `data/trips_history.csv` (3.642 dòng × 41 cột) — nguồn huấn luyện ETA

| Kiểm tra | Kết quả (đọc bằng pandas) |
|---|---|
| Trùng | 0 dòng trùng; `trip_id` duy nhất; không trùng (`route_id`, `departure_time_full`) |
| Null | Chỉ ở cột theo nguồn: 2.901 dòng TomTom thiếu `map_time_*`, `status`, thời tiết; 741 dòng thủ công thiếu `no_traffic/historic/traffic_delay/travel_mode`; `osrm_time_min` rỗng 3.642/3.642. Không null ở `actual_travel_time`, `distance_km`, tọa độ, giờ |
| Cờ nguồn | `is_simulated = 0` cho cả 3.642; `data_source` = tomtom_api 2.016 / tomtom_live 885 / manual 741; `label_type` = map_api_forecast / map_api_live / map_estimate (khớp từng cặp). **Không có dòng `measured`** (`data/measured/` chỉ có README + mẫu 1 dòng; `gps_logs/` rỗng) |
| Tọa độ | Mỗi tuyến R1-R3 đúng 1 cặp điểm đi/đến cố định (3 cặp O-D), trong khung HCM (lat 10.769-10.799, lon 106.700-106.723) |
| Múi giờ | `departure_time_full` không có múi giờ = giờ Việt Nam: thu thập dùng `VN_TZ` (`data/scripts/collect_tomtom.py`, raw lưu `+07:00`); runtime mặc định naive = UTC+7 (`trip_state_service.py:58-66`, `realtime_eta_service.py:74-75`). `hour`, `day_of_week`, `date` khớp `departure_time_full` 100%; `is_peak=1` đúng các giờ 7-9, 15-19 = `PEAK_HOURS` (`eta_features.py:25`). Không thấy lệch múi giờ |
| Đơn vị | phút / km / km/h nhất quán; `avg_speed_kmh` = `distance_km` ÷ (`actual_travel_time`/60) với sai khác ≤ 1 ở 3.642 dòng. `avg_speed_kmh`, `status` là hàm của nhãn: **không dùng làm đặc trưng** — đã đúng (`FEATURES`, `eta_features.py:23`, không chứa chúng) |
| Rò rỉ nhãn | `actual_travel_time == est_time_min` ở 100% dòng (nhãn chính là ước tính bản đồ, tên cột "actual" dễ gây hiểu nhầm — AUD-035, AUD-039). Đặc trưng huấn luyện không chứa nhãn. Rò rỉ nhẹ do `distance_km` phân biệt nguồn đã biết: `docs/data-notes.md` §3 (đã biết, không lập mã mới) |

**Nhãn mâu thuẫn giữa nguồn (đã biết từ `docs/data-notes.md` §3; số liệu đo lại hôm nay):**

| Tuyến | `map_estimate` (manual, 10/2026) TB phút / km | `map_api_forecast` (TomTom) TB phút / km | Tỉ lệ |
|---|---|---|---|
| R1 | 15,5 / 5,45 | 10,3 / 4,97 | 1,5× |
| R2 | 16,8 / 6,37 | 12,8 / 3,81 | 1,3× |
| R3 | 22,5 / 5,80 | 7,9 / 3,54 | 2,9× |

- `map_api_live` (TomTom 3 ngày 7-10/12) chỉ phủ thứ 2-5 (20:00 7/12 → 21:30 10/12), không có cuối tuần; `map_api_forecast` phủ đủ tuần 7-13/12 nhưng theo `collect_tomtom.py` là dự báo lịch sử gần như cố định theo (thứ, giờ). Dữ liệu `map_estimate` thuộc 19-31/10.
- `R2 map_api_live` có `distance_km` 3,71-7,91 (61 giá trị, 37 dòng > 5 km) trong khi forecast 3,80-3,82: TomTom trả tuyến khác lúc kẹt, nên "cùng tuyến" không cùng quãng đường.
- Số liệu mô hình công bố (`route_eta_model.metrics.json`): MAE time-split 1,14 phút (n=326) nhưng **leave-one-route-out** 7,93 / 3,25 / 6,58 phút (R1/R2/R3) — vì chỉ có 3 cặp O-D (`data/raw/osrm_reference.csv` 3 dòng). Trang `ModelEvaluationPage.jsx:214-215` ghi đúng "chưa có dữ liệu đo thật". Hệ quả: mọi con số ETA/độ chính xác là "mô hình học lại ước tính bản đồ" — **AUD-039** (kèm README `eta_model/README.md:44-52` lỗi thời: 741 chuyến, 1,43/2,67/2,9 so với 3.642 dòng, 7,93/3,25/6,58 trong `metrics.json`; `docs/danh_gia_ml_dl.md:241,252` viết "dữ liệu thật"); liên quan AUD-034.
- Tái lập huấn luyện phụ thuộc trạng thái: `osrm_time_min` rỗng nên `ref_time_min` lấy từ cache `osrm_reference.csv` (3 dòng) hoặc gọi OSRM thật; nếu cả hai thiếu rơi về `no_traffic_time_min` rồi `route_p05_approx` (`train_route_eta_model.py:150-176`) — số liệu `reference: osrm 3642` trong metrics không tái hiện được nếu cache mất và OSRM không truy cập được (chưa chạy lại, vì script ghi file).

### 1.2 `traffic_observations.csv`, `tomtom_*.csv`, `road_segments.csv`, ma trận

| File | Kết quả |
|---|---|
| `traffic_observations.csv` (3.705) | 741 `route` (`is_simulated=0`, manual) + 2.964 `segment` (`is_simulated=1`, `simulated`, ghi chú "route-level real speed × segment factor × noise"). 0 trùng khóa; null chỉ `segment_id` (741 dòng mức tuyến) và `note`. Trên 741 dòng mức tuyến, tốc độ trùng `trips_history` 741/741. `status` không đơn điệu theo tốc độ (vd. "Thông thoáng" từ 14,4 km/h; "Ùn tắc nghiêm trọng" tới 38,2 km/h ở mức đoạn) vì là mức tương đối so với tốc độ tự do của từng tuyến/đoạn — nên không so được giữa tuyến. Endpoint chỉ phục vụ 2.964 dòng mô phỏng: AUD-026 |
| `tomtom_trips.csv` (2.016) / `tomtom_live.csv` (885) | 0 trùng; `osrm_time_min` rỗng 100%; nhãn bằng chứng khớp `trips_history`. Live: nhịp 15 phút (14,5-15,0), không lỗ hổng > 60 phút; raw 888 ok vs 885 dòng cuối (3 dòng loại khi làm sạch, chưa truy nguyên). Raw TomTom không chứa chuỗi `key=` (0/2 file) |
| `road_segments.csv` (12) | 12/12 `needs_verification=1`, `coord_source=manual_approx`, cột OSRM rỗng; tổng `length_km_est` R1 5,31 / R2 6,61 / R3 5,31 km so với `distance_km` TB 5,07 / 4,45 / 4,00. Tọa độ đoạn R3 lệch (tỉ lệ chim bay 0,44 theo báo cáo chất lượng, `data_quality_report.md:121`). Endpoint `/traffic/summary` dùng file này (`endpoints.py:233`) |
| `travel_time_matrix.csv/.json`, `multi_stop_geometry.json` | Sản phẩm của `scripts/check_routing_system.py` (4 điểm, phút; CSV không ghi đơn vị, JSON ghi `durations_minutes`); ma trận bất đối xứng hợp lý (một chiều). Không module runtime nào đọc (grep) — chỉ là kết quả thử OSRM |
| `data/pipeline/output/*` | Bản sao 741 dòng thủ công khớp `trips_history` (cùng `trip_id`, sai khác nhãn/quãng đường = 0); `gps_simulated.csv` ở đây (3.090 dòng) khác bản 19.645 dòng của `gps_data/` — hai tập GPS mô phỏng cùng tồn tại |
| `eta_model/data/trips_features.csv` (54) | `is_simulated=1` nhưng `data_source=osrm_api` (hai nhãn trộn nghĩa: sinh bằng mô phỏng, giá trị lấy từ OSRM); chỉ dùng cho script huấn luyện (evidence §5.2) |

### 1.3 `gps_data/`

| File | Kết quả |
|---|---|
| `processed/delivery_orders.csv` (80 đơn / 20 chuyến) | 0 null, 0 trùng, `order_id` duy nhất; 80/80 `is_simulated=1`, nhãn "Điểm giao mô phỏng …". Tọa độ lat 10,766-10,813 / lon 106,670-106,745 (trong HCM). 5 điểm nằm giữa sông Sài Gòn: AUD-004 (đã biết) |
| `simulated/gps_simulated.csv` (19.645 điểm, 20 chuyến, 5 xe) | `is_simulated=1`, `data_source=simulated`, `geometry_source=synthetic` 100% (đường gấp khúc 3 đoạn, không theo đường thật — báo cáo `data_quality_report.md:59` thừa nhận); `route_offset_m` = 0 và `is_anomaly=0` ở mọi dòng của tập chính (bất thường chỉ ở `gps_scenarios/`); timestamp không có múi giờ (`2026-11-02 15:00:00`) |
| `gps_scenarios/S01..S06` (30.529) | tất cả `is_simulated=1`, `synthetic`. S06 cố ý chứa 18 lat null và 11 |lat|>90 để thử bộ lọc; backend chặn ở schema: `app/schemas/gps.py:17-18,37-38` (`ge/le`, `allow_inf_nan=False`) |
| `simulated/stop_events.csv` (80) | `on_time` = 88,75%, độ dư so với `window_end` TB −31,6 phút (khung giờ rộng): mọi chỉ số "đúng giờ" từ đây là vòng tròn (mô phỏng sinh ra cả giờ đến lẫn khung giờ), không dùng làm KPI |
| `processed/traffic_summary.csv` (855) | 171 dòng tuyến (`manual`, `is_simulated=0`) + 684 dòng đoạn (`simulated`, `is_simulated=1`); cờ đúng |
| `reports/data_provenance.csv` | Tổng: thật 741 (nhãn ước tính bản đồ), OSRM 0, mô phỏng 53.902, thủ công 12; khớp số đếm của tôi. Tên file tham chiếu (`processed/trips_history.csv`, `ml_features.csv`, `traffic_observations.csv`) không còn trong `gps_data/` |

### 1.4 Dữ liệu mô phỏng thay dữ liệu thật lúc chạy
Tham chiếu, không lặp: `evidence/2026-12-18.md` §5.2; AUD-026 (trang giao thông 100% mô phỏng), AUD-029 (trang chủ hệ số cứng), AUD-030 (không client GPS thật), AUD-004 (điểm trên sông), AUD-034 (mô hình rủi ro tắt, huấn luyện trên GPS mô phỏng). Bổ sung đã kiểm hôm nay: bảng đếm chuyến của trang chủ (`HomeDashboardPage.jsx:289-295`, từ `GET /api/v1/trips`) luôn gồm chuyến mẫu `TRIP_101` do `trip_state_service.py:155,206-207` tạo lại mỗi khi thiếu — số "tổng chuyến/tỉ lệ hoàn thành" lẫn dữ liệu minh họa (thuộc nhóm AUD-029). Trạng thái chuyến cũ (`PLANNED → IN_TRANSIT → COMPLETED`, `trip_state_service.py:277,336`) khác trạng thái tuyến ext (`PLANNED/IN_PROGRESS/COMPLETED`, `db.py` routes): hai bộ từ vựng cùng tồn tại, frontend mỗi trang dùng đúng một bộ (trang chủ: số chuyến theo cũ, bản đồ đội xe theo `monitor`) — chưa thấy nhầm lẫn thực.

### 1.5 Hồ sơ dữ liệu — AUD-035
Từ điển `data_dictionary.xlsx` lệch 6/20 cột và bỏ sót 27/41 cột; báo cáo chất lượng GPS trỏ tới `prepare_week4_data.py` không có trong git và đường dẫn `data/simulated/…`; `gps_simulator.py build` / `traffic_summary.py` đọc `gps_data/processed/traffic_observations.csv` không tồn tại. Xem AUD-035.

## 2. Luồng frontend ↔ backend ↔ DB

### 2.1 Hợp đồng ngầm đã kiểm

| Hợp đồng | Nơi | Kết quả |
|---|---|---|
| `stop_etas[].order_id` = `order_code` (không phải `order_id` số) | tạo chuyến cũ: `routes_service.py:128`; ETA: `realtime_eta_service.py` (`_stop_etas`, `:187,361`); khớp: `fleetView.js:39-45` | **Đúng** và có test (`tests_ext/test_ext_flow.py:377,398`, `FleetVehicleMarkers.test.js:188-196`). Nhưng không có tài liệu, cùng tên trường hai nghĩa: AUD-038 |
| `order_code` sinh sau INSERT | `orders_service.py:52-53` | Trong cùng `db.tx()`, không có đơn thiếu mã sau commit; cột `UNIQUE` nhưng nullable (`db.py`) — chưa gây lỗi |
| Trùng `order_id` trong một chuyến | `trips.py:158` (422), `schemas/route.py:60-63` | Có kiểm |
| Trường `live` tùy chọn/null | `routes_service.py:199-213` (`live` vắng nếu chuyến cũ mất; `eta_stale` luôn có), `fleetView.js:30-31`, `mapConfig.js:117-121`, `FleetVehicleMarkers.js:25-49` (`!= null`) | Frontend xử lý đủ: tuyến chưa GPS, ETA cũ, thiếu `live`. Điểm yếu: khi chuyến mất khỏi `trips.db` thì `live` biến mất im lặng, tuyến vẫn `IN_PROGRESS` (đã nêu ở AUD-017) |
| Hai cổng ghi chuyến, hai file SQLite | `trips.db` (JSON blob theo chuyến, `trip_state_service.py:195-232`) và `logistics_ext.db` (SCHEMA `db.py`, 19 bảng); nối bằng `routes.trip_id TEXT UNIQUE` không có khóa ngoại liên CSDL | Đã biết: AUD-017 (lệch khi `reset`/`gps/ingest`/mất file), AUD-014 (1 worker), AUD-006 (không đăng nhập). Docker đã đặt `TRIP_DB_PATH` cùng volume (`docker-compose.yml:28,31`); chạy cục bộ `trips.db` ở `backend/data/`, `logistics_ext.db` ở `backend/logistics_ext/core/data/` (hai thư mục khác nhau, cùng bị `.gitignore`) — không có sao lưu/tài liệu vận hành (gộp vào AUD-017/AUD-005) |
| Thời gian | `ext`: `now_iso()` UTC `+00:00` (`db.py:243-244`); `deadline` giữ nguyên chuỗi khách gửi, đọc lại bằng `legacy.parse_timestamp` (naive = +07, `trip_state_service.py:58-66`); `validate_deadline` kiểm tương lai (`orders_service.py:14-23`) | Nhất quán; không thấy lệch múi giờ |
| Tọa độ | `orders.lat/lng` CHECK ±90/±180 (`db.py`), thêm `geo_quality.check_delivery_point` (`orders_service.py`); GPS schema `ge/le` | Tốt; kiểm HCM chỉ khi có dữ liệu bản đồ (`vn_geo_quality.sqlite`, được git theo dõi) |
| Lược đồ DB | `CREATE TABLE IF NOT EXISTS` + `ALTER TABLE` bọc `try/except` cho 2 cột (`db.py:263-269`); không bảng phiên bản schema | Đủ cho đồ án; nâng cấp schema sau này không có lối đi an toàn (ghi nhận, không lập mã) |
| Lỗi HTTP phía client | `api.js:40-48`: `detail` mảng (422 của FastAPI) bị `JSON.stringify` hiện thô; không timeout | AUD-037 |

### 2.2 Điểm cần biết khi vận hành
- Trang Theo dõi dùng `/api/v1` + WebSocket `/ext/api/ws/trips/{id}` (poll nội bộ 2 s, `realtime.py:18,41`), trang chủ dùng `/ext/api/monitor` (poll 12 s — AUD-016); hai nguồn cùng đọc kho chuyến nhưng qua hai đường (đã nêu AUD-017).
- Mọi lời gọi frontend đều có route backend khớp (38/38, evidence §4.1); route backend không ai gọi liệt kê ở evidence §4.2 và AUD-033.

## 3. Dịch vụ ngoài và khi chúng sập

| Dịch vụ | Dùng ở | Khi sập / chậm | Đánh giá |
|---|---|---|---|
| **OSRM demo công cộng** (`router.project-osrm.org`, mặc định `osrm_config.py:15`) | ETA từng GPS, so sánh tuyến, tạo chuyến, multistop, reopt, phát lại | ETA: rơi về đường chim bay ×1,3, 25 km/h, nhãn `osrm_fallback` và hạ độ tin cậy (`realtime_eta_service.py:19-20,253-262,317-321`); `/routes/compare`: 502 (`real_routes.py:39-47`); ứng viên tuyến: `[]` im lặng (AUD-010); tạo tuyến ext: gọi đồng bộ khi giữ khóa DB (AUD-015) rồi dùng đường thẳng; `GET /health/ready` báo `osrm_reachable` và `ready=false` (`endpoints.py:466-486`) | Dự phòng có sẵn và gắn nhãn. Nhưng mặc định là máy chủ demo chỉ để trình diễn, cấm dùng nhiều (nguồn: [cộng đồng OSM](https://community.openstreetmap.org/t/osrm-route-api-rate-limit/114082)), không User-Agent/giới hạn tốc độ, cache 60 s: **AUD-036** (+ AUD-019). Không đo được tần suất gọi thật; chưa kiểm hành vi bị 429 ngoài thiết kế `osrm_client.py` (retry 429/5xx) |
| **Nominatim** (geocode) | `geocode.py` | 502 kèm thông báo (`:62-63`); có User-Agent riêng, 1 req/s, cache 500 mục (không hết hạn), `NOMINATIM_URL` đổi được | Tuân thủ chính sách tốt; khóa toàn cục giữ cả lúc gọi mạng: AUD-037 |
| **OpenGIS** (`maps.opengis.vn`, style + tile) | `mapConfig.js:6-45`, `OpenGisMap.jsx:144-165` | Lỗi style/vector → tự chuyển sang raster; lỗi tiếp → banner "Không thể tải … OpenGIS" (`:158-165`). Ghi công đầy đủ ở `OPENGIS_ATTRIBUTION` (`mapConfig.js:10`). Máy kiểm thử không tới được host (đã xác nhận) | Hành vi thật chưa kiểm: AUD-002. Chưa kiểm trang còn dùng được (bảng, ETA) khi bản đồ lỗi |
| **TomTom** | Chỉ script thu thập (`data/scripts/collect_tomtom.py`); không có trong `app/`, `logistics_ext/`, `src/` (grep) | Runtime không phụ thuộc. Key qua `TOMTOM_API_KEY` (không có trong repo; raw không chứa `key=`); hết quota → thoát mã 1, dữ liệu cũ nguyên vẹn (`:42,201`). Thu thập định kỳ đã dừng sau 21:30 10/12/2026 (885 dòng live) | "Traffic Integration" thực chất offline (AUD-026). Điều khoản dùng dữ liệu TomTom cho đồ án: chưa kiểm (script tự dặn kiểm tra) |
| **Google Fonts** | `frontend/index.html:7-10`, 4 trang `logistics_ext/web/*.html:7-9` | Mất mạng → font hệ thống; mỗi lần mở trang gửi yêu cầu tới bên thứ ba | Chưa kiểm hiển thị khi offline; ảnh hưởng thấp |
| **Mô hình** (`eta_model/models/*.joblib` được git theo dõi; `risk_model.joblib` gitignored) | `route_eta_model.py:46-56` | Thiếu/hỏng: ghi log và trả `None` → ETA dùng thời gian OSRM thô (`OSRM_NO_ML`, `realtime_eta_service.py:20`; `real_routes.py:56` `osrm_fallback_not_ml`); `ready=false` khi `model_loaded` sai (`endpoints.py:468,486`). `scikit-learn==1.9.1` ghim (`requirements.txt`) vì `joblib` nhạy phiên bản. `risk_model.joblib` (154.563 B có trên đĩa, không trong git) tắt mặc định (`ml/risk_model/data.py:14-15`) | ETA suy giảm có kiểm soát; mô hình rủi ro không đi kèm bản clone — đã nêu AUD-034. Hành vi khi bật `EXT_RISK_MODEL=1` mà thiếu file: chưa kiểm |
| **SQLite cục bộ** | hai file DB | Mất `trips.db` khi `logistics_ext.db` còn → tuyến trỏ chuyến không tồn tại (AUD-017); mất tài khoản: AUD-005 | Đã ghi |

## 4. Vấn đề trong báo cáo này

| Mã | Mức | Tóm tắt |
|---|---|---|
| AUD-035 | MEDIUM | Từ điển dữ liệu cũ (6/20 cột lệch, 27/41 cột thiếu, `actual_*` hiểu nhầm); báo cáo chất lượng GPS trỏ script/đường dẫn không còn; `gps_simulator build` không chạy được từ cấu trúc hiện tại |
| AUD-036 | LOW | OSRM demo công cộng không User-Agent/giới hạn tốc độ; TTL cache 60 s lệch tài liệu 600 s |
| AUD-037 | LOW | Geocode giữ khóa toàn cục khi gọi mạng (cache cũng chờ); `fetch` không timeout |
| AUD-038 | LOW | `order_id` hai nghĩa giữa các API (số vs `order_code`), không có tài liệu |
| AUD-039 | MEDIUM | Nhãn ETA 100% là ước tính bản đồ (3.642/3.642 bằng nhau, 0 dòng đo thật); MAE 1,14 là độ khớp với ước tính; README mô hình và chữ "dữ liệu thật" lỗi thời. Dự án đã công bố bản chất nhãn ở nhiều nơi nhưng không đồng nhất |

Điều đã biết, không lập mã mới: hai nguồn nhãn mâu thuẫn (`docs/data-notes.md` §3); AUD-004, 002, 010, 015, 016, 017, 019, 026, 029, 030, 033, 034.

## 5. Không phát hiện / chưa kiểm
- Không phát hiện: trùng lặp, null bất thường, tọa độ ngoài HCM, lệch đơn vị/múi giờ, rò rỉ nhãn vào đặc trưng, cờ `is_simulated` sai ở các file kiểm.
- Chưa kiểm: hành vi thật của OpenGIS/OSRM demo (mạng bị chặn), tần suất gọi OSRM khi nhiều xe, khả năng chạy lại `gps_simulator.py build`/`prepare_*` (script ghi file), điều khoản dữ liệu TomTom, `EXT_RISK_MODEL=1` khi thiếu file, hiển thị khi offline (Google Fonts, bản đồ lỗi), nguồn gốc 3 dòng TomTom live bị loại.
