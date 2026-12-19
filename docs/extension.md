# Phần mở rộng: quản lý giao hàng nhiều điểm

Gói `backend/logistics_ext` bổ sung tài khoản, khách hàng, đơn hàng, shipper, tuyến nhiều điểm, cảnh báo giao trễ và thông báo.
Nó **chạy cạnh** hệ thống ETA gốc và không sửa `app/`, `src/`, `eta_model/` hay dữ liệu; chỉ gọi các hàm công khai
(tạo chuyến, nhận GPS + tính ETA, tối ưu thứ tự giao). Hướng dẫn chạy và danh sách chức năng: `backend/logistics_ext/README.md`.

## Vị trí trong kiến trúc
```
Giao diện /ext (HTML tĩnh)  ->  /ext/api/*  (logistics_ext: tài khoản, đơn, tuyến, cảnh báo, thông báo; SQLite riêng)
                                      |  gọi hàm công khai
                                      v
                    app.api.v1 (tạo chuyến, /gps/ingest, /routes/multistop)  ->  OSRM + Random Forest ETA
```

## Phân quyền
| Thao tác | Khách | Nhân viên | Shipper | Admin |
|---|---|---|---|---|
| Đăng ký / đăng nhập | có | tạo bởi admin | tạo bởi admin | tạo bởi admin |
| Tạo, sửa (khi Mới tạo), hủy đơn của mình | có | – | – | – |
| Xác nhận, sửa, hủy đơn; phân công; xem cảnh báo và tiến độ | – | có | – | có |
| Bắt đầu giao, gửi GPS, báo giao thất bại (tuyến của mình) | – | – | có | – |
| Tạo tài khoản nhân viên/shipper | – | – | – | có |

## Ba cơ chế "rủi ro trễ" — khác mục đích, không trùng lặp (audit 12/2026, F-07)

Dự án có 3 khái niệm cùng tên miền "rủi ro trễ"/"delay risk" nằm ở 3 file khác nhau — đã xác minh
bằng đọc code: đây là 3 cơ chế có mục đích thật sự khác nhau, không phải viết lại trùng lặp, nhưng
dễ gây nhầm cho người đọc code mới nếu không có chỗ nào giải thích ranh giới. Tóm tắt:

- **`app/services/realtime_eta_service.py`** (nhãn `delay_risk` gốc): hệ ETA **cũ**, theo dõi
  1 điểm kế tiếp của 1 chuyến — tính ETA realtime cho điểm đó và gắn nhãn delay_risk đơn giản
  (so ETA với deadline). Đây là cơ chế hiển thị mặc định, luôn bật.
- **`backend/src/delay_risk_detector.py`** (`assess`/`decide_reoptimization`, dùng trong
  `logistics_ext/services/route_optimization/reopt_service.py`): tính lại ETA cho **mọi điểm còn
  lại** của một tuyến nhiều điểm (không chỉ điểm kế tiếp) sau mỗi lần nhận GPS, phân loại rủi ro
  trễ từng đơn, và quyết định
  có nên tính lại thứ tự tuyến hay không. Đây là phần "cảnh báo nguy cơ trễ hạn" + "tính lại tuyến
  khi có sự cố" thật sự của đề tài — chạy qua `logistics_ext`, không đụng `app/`.
- **`logistics_ext/ml/risk_model.py`**: mô hình hồi quy phân vị học máy, **tùy chọn, tắt mặc định**
  (bật bằng `EXT_RISK_MODEL=1`, xem mục dưới) — một cách ước lượng rủi ro trễ khác, thay thế được
  cho phần phân loại rủi ro của `delay_risk_detector.py` khi bật, nhưng không bắt buộc.

Không cơ chế nào ở trên thay thế hoàn toàn cơ chế kia; mỗi cái phục vụ một lớp khác nhau (hệ cũ
theo dõi đơn lẻ / hệ mở rộng theo dõi cả tuyến / mô hình ML tùy chọn).

## Đánh giá cảnh báo trễ
`scripts/eval_delay_warning.py` phát lại 30 chuyến GPS mô phỏng (6 kịch bản S01–S06), gọi đúng hàm tính ETA của hệ thống và đo
sai số ETA, precision/recall của cảnh báo, tỉ lệ bỏ sót. Kết quả: `docs/report/danh_gia_canh_bao_tre.md`.
Chạy `--offline` để đo đường ETA dự phòng; đặt `OSRM_BASE_URL` tới OSRM thật để đo đường ML.

## Kiểm thử
`cd backend && python -m pytest tests_ext -c pytest_ext.ini --cov=logistics_ext` (CI: `.github/workflows/ci-ext.yml`).

## Mô hình cảnh báo trễ bằng học máy (tùy chọn)
Hồi quy phân vị cho cảnh báo trễ, tắt mặc định: `python scripts/train_risk_model.py --offline`, rồi chạy với `EXT_RISK_MODEL=1`.
Kết quả đo và giới hạn: `docs/danh_gia_ml_dl.md`.

## Bản đồ OpenGIS Việt Nam (12/2026)

Bản đồ (MapLibre GL JS + OpenGIS Việt Nam, `maps.opengis.vn`) đã có sẵn từ trước: cấu hình tập
trung ở `frontend/src/config/mapConfig.js`, component chính `frontend/src/components/map/OpenGisMap.jsx`
(4 kiểu bản đồ: tiêu chuẩn/vệ tinh/địa hình/nền tối, vector tile + fallback raster khi lỗi mạng),
dùng cho theo dõi 1 chuyến (`LiveVehicleMap` → trang "Theo dõi chuyến") và điểm giao hàng.

Bổ sung đợt này — **bản đồ tổng quan đội xe (nhiều xe cùng lúc)**: trang "Trang chủ" (chỉ
nhân viên/quản trị) giờ gọi `GET /ext/api/monitor` thật (trước đó card này chỉ hiển thị 4 điểm
tĩnh giả lập) để vẽ vị trí GPS của TẤT CẢ xe đang chạy/chờ xuất phát cùng lúc, với màu phân biệt
theo trạng thái xe (`frontend/src/config/mapConfig.js#VEHICLE_STATUS_COLORS`):
đang di chuyển / đang đứng yên / có nguy cơ trễ / chưa xuất phát (suy luận ở tầng hiển thị từ
`delay_risk` + thời điểm tín hiệu GPS gần nhất — xem `resolveVehicleStatus`), cộng với đường
phác thảo kho→các điểm giao và quỹ đạo GPS thực tế từng xe
(`frontend/src/components/map/FleetVehicleMarkers.js`). Backend: `routes_service.get_route()`
có thêm tham số `with_trail` (mặc định tắt, chỉ bật trong `monitor()`) để kèm theo tối đa 40 điểm
GPS gần nhất của mỗi tuyến đang chạy.

Khách hàng/shipper vẫn thấy bản đồ mạng lưới minh hoạ tĩnh như trước (không đổi hành vi cho họ) —
`/ext/api/monitor` chỉ cho phép nhân viên/quản trị gọi.

Nguồn tile: dùng server `maps.opengis.vn` từ xa (không tự host) theo lựa chọn của người dùng.
Hai file `vietnam.mbtiles`/`vietnam.pmtiles` (bản đồ vector Việt Nam, zoom 3-13, do người dùng
cung cấp) chỉ được kiểm tra hợp lệ, không được tích hợp vào hệ thống — có thể dùng sau này nếu
quyết định tự host.

### Bản đồ thành lớp hiển thị vận hành (Phase 4–7, 12/2026)

**Phase 4 — ETA trên bản đồ.** Mọi con số lấy từ hệ thống ETA có sẵn, không tự tính hay mô phỏng ở
frontend:

| Hiển thị | Xe (popup marker "XE") | Điểm giao (popup marker số) | Nguồn |
|---|---|---|---|
| Giờ tới dự kiến | điểm tiếp theo + điểm cuối | từng điểm | `last_timestamp` + số phút ETA (ETA tính tại thời điểm GPS đó) |
| Thời gian chạy còn lại | điểm tiếp theo + điểm cuối | từng điểm | `current_eta_min`, `eta_to_last_stop_min`, `stop_etas[].eta_min` |
| Quãng đường còn lại | tới điểm tiếp theo + tổng | từng điểm | `remaining_distance_km`, `remaining_total_distance_km`, `stop_etas[].distance_km` |
| Thứ tự giao | điểm tiếp theo `#seq` | số trên marker = `seq` thật trong tuyến | `route_stops.seq` |
| Rủi ro trễ | điểm tiếp theo | theo hạn riêng của điểm | `delay_risk`, `stop_etas[].delay_risk` |
| Trạng thái | màu xe + tiến độ x/y điểm | màu điểm (đã giao/có nguy cơ/trễ/chưa) | `route_stops.status` |

`stop_etas` (mới, `app/services/realtime_eta_service.py::_stop_etas`): ETA từng điểm còn lại **khớp đúng**
ETA điểm tiếp theo và điểm cuối hệ thống đã tính; các điểm giữa nội suy theo thời gian từng chặng của chính
đường OSRM/dự phòng đã dùng, cộng thời gian giao dự kiến các điểm phía trước — không thêm mô hình. Tuyến chưa
nhận GPS: hiện "Chưa có", không suy ra số; xe chưa có GPS không được vẽ (vị trí trong trạng thái chuyến lúc đó
chỉ là toạ độ kho đặt sẵn).

**Phase 5 — Kiến trúc định tuyến.** Dự án **đã có** máy định tuyến: OSRM (`osm/routing/*`, cấu hình
`OSRM_BASE_URL`; mặc định máy chủ demo công cộng `router.project-osrm.org` — giới hạn lượt gọi, không dành cho
vận hành thật; tự host bằng `osrm/docker-compose.yml`). Không thêm GraphHopper: OSRM đã đáp ứng (đường đi + thời
gian từng chặng + ma trận cho tối ưu nhiều điểm); GraphHopper chỉ đáng cân nhắc khi cần hạn chế theo tải trọng/
loại xe tải ngay trong máy định tuyến. **Tile OpenGIS chỉ là nền bản đồ, không định tuyến** — mọi đường đi trên bản
đồ đều do backend tính. Năm thành phần tách riêng:

| Thành phần | Nơi ở | Phụ thuộc |
|---|---|---|
| Vẽ bản đồ | `frontend/src/components/map/*` (MapLibre + tile OpenGIS) | chỉ đọc JSON từ API |
| Tính đường | `osm/routing/*` (OSRM; ETA, so sánh tuyến) và `backend/src/osrm_client.py` (retry/backoff; nhiều điểm, reopt) — hai client, chung `OSRM_BASE_URL` (AUD-019) | không biết gì về bản đồ |
| Theo dõi GPS | `app/services/trip_state_service.py`, `logistics_ext/services/tracking/` | bộ lưu trạng thái không gọi OSRM; nhưng endpoint nhận GPS gọi ETA (OSRM + ML) đồng bộ ngay trong request |
| Dự báo ETA | `app/services/realtime_eta_service.py` + `eta_model/` | gọi OSRM, dự phòng khi OSRM lỗi |
| Tối ưu tuyến | `logistics_ext/services/route_optimization/*`, `/api/v1/multistop` | gọi OSRM (ma trận) |

**Phase 6 — Hiệu năng.**
- Cập nhật GPS: marker xe và điểm giao giữ theo khoá (`Map`), mỗi lần poll 12 giây chỉ dời vị trí/đổi màu/đổi nội
  dung popup của marker thật sự đổi; popup đang mở không bị đóng; không tạo lại bản đồ, không nạp lại style.
- Gom cụm điểm giao (`markerClustering.js`): chỉ khi ≥ 30 điểm và zoom < 14, gom theo lưới 48 px trên màn hình;
  bấm cụm để phóng to. Xe không gom (ít, và màu trạng thái từng xe là thông tin chính).
- Vẽ tuyến: đường còn lại theo đường bộ (OSRM `overview=full`, có thể vài nghìn điểm) được rút gọn Douglas–Peucker
  ~2 m ngay ở backend trước khi gửi `/monitor` (`simplify_linestring`), và lần nữa ở trình duyệt; `setData` bị bỏ qua khi dữ liệu tuyến không đổi.
- Tải lười: trang chủ chỉ tải `maplibre-gl` (~318 KB gzip) khi tới phần bản đồ (`React.lazy`); phần dữ liệu thuần
  tách sang `fleetView.js` để không kéo theo maplibre.
- Lỗi tile/style: style vector lỗi → tự chuyển tile raster OpenGIS; tile lỗi (HTTP ≥ 400) → thông báo + nút
  "Thử lại", marker vẫn hiển thị; lớp "Đang tải bản đồ OpenGIS…" khi khởi tạo và khi đổi kiểu bản đồ.
- Ghi công: dòng ghi công bắt buộc hiển thị đầy đủ, nguyên văn (`compact: false`). Không tải hàng loạt tile:
  MapLibre chỉ xin tile trong khung nhìn, một bản đồ dùng chung cho mọi lần cập nhật.

**Phase 7 — Kiểm thử.** Chrome thật (headless, WebGL phần mềm), backend thật với dữ liệu dựng qua API (3 tuyến, 37
điểm, 2 xe có GPS), 19/19 mục đạt + 2 mục lỗi style + 2 mục lỗi tile: bản đồ tải; đổi 3 kiểu bản đồ (nạp đúng style +
tile, giữ marker, vẽ lại tuyến); marker xe = số xe có GPS; GPS mới không tạo lại canvas/không nạp lại style, marker xe
dời chỗ, marker cũ được giữ; tuyến hiển thị; đủ 37 điểm, đánh số theo từng tuyến, gom cụm không làm mất điểm; ETA
trong popup xe và điểm giao khớp `/ext/api/monitor` cả trước và sau GPS mới; trang Theo dõi GPS cũ vẫn chạy; không
lỗi JavaScript. **Giới hạn:** máy kiểm thử không truy cập được `maps.opengis.vn`, nên style/tile OpenGIS được giả
lập — kiểm được code tích hợp, **không** kiểm được server OpenGIS thật (cần mở trên máy có mạng để xác nhận).

**File đã sửa (Phase 4–7):**
- `backend/app/services/realtime_eta_service.py` — `stop_etas`, các chặng (`legs`) từ OSRM/dự phòng.
- `backend/app/services/trip_state_service.py` — lưu `stop_etas` cùng các chỉ số ETA sống.
- `backend/logistics_ext/services/route_optimization/routes_service.py` — `live` thêm `stop_etas`,
  `remaining_total_distance_km`; riêng `/monitor` thêm `remaining_geometry`.
- `frontend/src/components/map/FleetVehicleMarkers.js` — marker xe cập nhật tại chỗ, popup ETA đầy đủ, đường còn
  lại theo đường bộ + rút gọn.
- `frontend/src/components/map/fleetView.js` (mới) — `buildFleetStops`, `formatArrival` (không phụ thuộc maplibre).
- `frontend/src/components/map/DeliveryMarkers.js` — marker điểm giao cập nhật tại chỗ theo khoá.
- `frontend/src/components/map/DeliveryPopup.js` — rủi ro trễ riêng từng điểm, xe, quãng đường còn lại.
- `frontend/src/components/map/markerClustering.js` (mới) — gom cụm điểm giao.
- `frontend/src/components/map/RouteLayer.js` — bỏ qua `setData` khi không đổi.
- `frontend/src/components/map/OpenGisMap.jsx` — registry theo khoá, gom cụm theo zoom, trạng thái tải, ghi công đầy đủ.
- `frontend/src/pages/HomeDashboardPage.jsx` — bản đồ tải lười, điểm giao từ `buildFleetStops`.
- Test: `backend/tests/test_stop_etas.py`, `tests_ext/test_ext_flow.py` (monitor),
  `frontend/src/components/map/__tests__/FleetVehicleMarkers.test.js`.

**Sau review (12/2026):** đổi kế hoạch chuyến (điểm thất bại/hủy, thêm đơn, đổi thứ tự) giờ bỏ `stop_etas` và
đường còn lại cũ, gắn cờ `eta_stale` tới lần nhận GPS kế tiếp — bản đồ hiện "Đang tính lại" thay vì số cũ
(`logistics_ext/adapters/legacy_eta.py::_invalidate_live_eta`). Điểm thất bại/hủy có màu và nhãn riêng. Gom cụm
tính lại cả khi kéo bản đồ. Còn biết: nhịp chạy dự phòng chỉ đếm điểm COMPLETED (điểm thất bại không có giờ tới),
ảnh hưởng nhỏ nhờ tiên nghiệm và chặn biên.
