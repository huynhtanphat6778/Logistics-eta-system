# Sổ vấn đề (ISSUES)

Quy tắc, thang mức độ, mẫu: xem `README.md`. Mã `AUD-NNN` cố định, không đánh lại. Lần phát hiện: **Lần #1 (18/12/2026)**.
Trạng thái: MỞ · ĐANG ĐIỀU TRA · ĐÃ DUYỆT SỬA · ĐÃ SỬA · BỎ QUA.
Mã kế tiếp còn trống: **AUD-040**. Thăm dò chạy thật cho AUD-021..027: `probes/` (xem `probes/README.md`).

## Bảng tóm tắt
| Mã | Tên | Mức | Trạng thái | Báo cáo | Phát hiện |
|---|---|---|---|---|---|
| AUD-001 | Nhịp dự phòng không tính điểm giao thất bại/hủy | LOW | MỞ | BUSINESS_LOGIC_REVIEW §ETA; FEATURE_GAP #5 | Lần #1 (biết từ review 18/12) |
| AUD-002 | Tile server OpenGIS chưa kiểm thật | MEDIUM | MỞ | DATA_INTEGRATION_REPORT §3 | Lần #1 (biết từ review 18/12) |
| AUD-003 | Chạy `tests` + `tests_ext` chung 1 tiến trình: 4 test lỗi | MEDIUM | MỞ | evidence §2 (số liệu); IMPROVEMENT_ROADMAP đợt 3 | Lần #1 |
| AUD-004 | 5 điểm giao mô phỏng nằm giữa sông Sài Gòn | LOW | MỞ | DATA_INTEGRATION_REPORT §4; BUSINESS_LOGIC_REVIEW | Lần #1 (biết từ docs/danh_gia_ml_dl.md 5.4) |
| AUD-005 | Báo mất toàn bộ tài khoản đăng nhập khi chạy `start.ps1` | HIGH (tạm) | ĐANG ĐIỀU TRA (đã giảm thiểu, 74c035f) | DATA_INTEGRATION_REPORT §3 (SQLite cục bộ) | Lần #1 (người dùng báo 18/12 21:33) |
| AUD-006 | API `/api/v1` ghi dữ liệu không cần đăng nhập (gps/ingest, trips, reset, routes) | HIGH | ĐÃ SỬA (b6e062c) | CODE_QUALITY_REPORT | Lần #1 |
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
| AUD-017 | Hai hệ thống theo dõi chuyến chung một kho trạng thái, hai cổng ghi, không có đối soát: `/api/v1` có thể làm lệch `logistics_ext.db` | MEDIUM | ĐÃ SỬA (b6e062c) | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-018 | Tài liệu kiến trúc lệch thực tế sau Phase 4 (tên file phẳng, "vi phạm F-01" đã dọn, 376 test, bảng OSRM chỉ 1 client) | LOW | ĐÃ SỬA (74c035f) | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-019 | Hai client OSRM chạy ở runtime với chính sách timeout/thử lại/cache khác nhau | LOW | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-020 | Adapter `legacy_eta.py` gọi handler HTTP của `app` và sửa tay dict trạng thái; test kiến trúc chỉ quét `services/`; `main.py` có tác dụng phụ khi import | LOW | MỞ | ARCHITECTURE_REVIEW | Lần #1 |
| AUD-021 | Đơn `IN_DELIVERY` không có lối thoát khi xe hỏng / shipper bị khóa: không đổi ngược trạng thái, không hủy/gán lại tuyến | HIGH | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-022 | Xe chạy ngang trong bán kính 150 m (1 lần GPS) là tự động `DELIVERED` và báo khách "giao thành công"; shipper không sửa được | HIGH | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-023 | Cảnh báo trễ chỉ xét điểm kế tiếp; điểm phía sau sẽ trễ không báo; ngưỡng at_risk và cách tính "giao xong" lệch giữa 3 nơi | MEDIUM | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-024 | Tuyến > 5 điểm: không tối ưu thứ tự (im lặng) và không bao giờ có đề xuất tính lại, dù cho phép tới 20 điểm | MEDIUM | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-025 | Kiểm tải trọng / vùng cấm bị bỏ qua khi shipper chưa gán xe hoặc đơn không khai cân; xe `MAINTENANCE` vẫn nhận tuyến mới | MEDIUM | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-026 | Trang giao thông hiển thị 100% dữ liệu mô phỏng (2.964/2.964 dòng) mà không gắn nhãn; ETA không dùng giao thông trực tiếp | MEDIUM | ĐÃ SỬA (74c035f) | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-027 | `create_route` kiểm điều kiện ngoài giao dịch: hai nhân viên giao cùng lúc → một shipper có 2 tuyến (đã tái hiện) | MEDIUM | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-028 | Sự cố: không chống báo trùng, không nối với giao thất bại/trạng thái đơn, `resolve` không hoàn trả xe | LOW | MỞ | BUSINESS_LOGIC_REVIEW | Lần #1 |
| AUD-029 | Trang chủ: bộ lọc Hôm nay/7 ngày/30 ngày chỉ nhân hệ số cứng, số dự phòng cứng hiển thị như thật | MEDIUM | ĐÃ SỬA (74c035f) | FEATURE_GAP_REPORT | Lần #1 |
| AUD-030 | Không có client gửi GPS thật: mọi nguồn GPS là phát lại mô phỏng hoặc nhập tay | MEDIUM | MỞ | FEATURE_GAP_REPORT | Lần #1 |
| AUD-031 | Khách không thấy ETA và không được báo nguy cơ trễ (cảnh báo chỉ gửi nhân viên) | LOW | MỞ | FEATURE_GAP_REPORT | Lần #1 |
| AUD-032 | Đơn `FAILED` là trạng thái cụt: không giao lại/hoàn kho, lý do tự do, không bằng chứng giao | MEDIUM | MỞ | FEATURE_GAP_REPORT | Lần #1 |
| AUD-033 | Chức năng điều phối có API nhưng không giao diện nào: duyệt đề xuất tính lại, sự cố, nhật ký, lịch sử ETA | MEDIUM | MỞ | FEATURE_GAP_REPORT | Lần #1 |
| AUD-034 | Không có vòng phản hồi chất lượng ETA/cảnh báo; mô hình rủi ro tắt mặc định và không đóng gói | MEDIUM | MỞ | FEATURE_GAP_REPORT | Lần #1 |
| AUD-035 | Hồ sơ dữ liệu lệch thực tế: từ điển dữ liệu cũ, báo cáo chất lượng GPS trỏ tới script/đường dẫn không còn, `gps_simulator build` không chạy được từ cấu trúc hiện tại | MEDIUM | ĐÃ SỬA MỘT PHẦN (74c035f) — ghi nhận ở docs; `data/`/`gps_data/` chưa sửa | DATA_INTEGRATION_REPORT | Lần #1 |
| AUD-036 | Gọi OSRM demo công cộng không User-Agent, không giới hạn tốc độ; TTL cache mặc định (60 s) lệch tài liệu (600 s) | LOW | MỞ | DATA_INTEGRATION_REPORT | Lần #1 |
| AUD-037 | Geocode giữ khóa toàn cục khi gọi Nominatim (cả lượt trúng cache cũng chờ); client `fetch` không có timeout | LOW | MỞ | DATA_INTEGRATION_REPORT | Lần #1 |
| AUD-038 | Hợp đồng ngầm: `order_id` mang hai nghĩa giữa các API (khóa số trong CSDL vs `order_code` trong `stop_etas`/chuyến), không có tài liệu | LOW | MỞ | DATA_INTEGRATION_REPORT | Lần #1 |
| AUD-039 | Mọi nhãn ETA là ước tính của nhà cung cấp bản đồ (0 dòng đo thật): MAE 1,14 phút là độ khớp với ước tính; README mô hình và tài liệu có số/chữ "dữ liệu thật" lỗi thời | MEDIUM | ĐÃ SỬA (74c035f) — phần thu chuyến đo thật vẫn MỞ | DATA_INTEGRATION_REPORT | Lần #1 |

<!-- Thêm vấn đề mới: một dòng vào bảng trên (AUD-006...) + một mục "## AUD-006" ở cuối file. -->

## AUD-001 — Nhịp dự phòng không tính điểm giao thất bại/hủy
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026, biết từ review 18/12; báo cáo: BUSINESS_LOGIC_REVIEW §ETA)
- **Vị trí:** `backend/app/services/realtime_eta_service.py:128-140` (`observed_fallback_speed_kmh`); ghi nhận tại `docs/extension.md:161`.
- **Hiện trạng:** hàm chỉ lấy điểm `status == "COMPLETED"` có `completed_at` (dòng 130). Thời gian chạy `drive_min` = giờ giao điểm COMPLETED cuối − `departed_at` (dòng 135); quãng đường chỉ cộng depot → các điểm COMPLETED (dòng 131-134). Điểm thất bại/hủy không có `completed_at` nên không vào danh sách. `docs/extension.md:161` ghi "nhịp chạy dự phòng chỉ đếm điểm COMPLETED … ảnh hưởng nhỏ nhờ tiên nghiệm và chặn biên".
- **Nguyên nhân:** phần đường vòng/thời gian dừng ở điểm thất bại nằm trong `drive_min` nhưng quãng đường tương ứng không nằm trong `dist_km`.
- **Ảnh hưởng:** nhịp bị ước chậm hơn thực tế, chỉ ở nhánh dự phòng (OSRM lỗi) và chuyến có điểm thất bại/hủy xen giữa. Giảm nhẹ bởi tiên nghiệm `PACE_PRIOR_KM = 2.0` (dòng 124) và chặn 5–60 km/h (dòng 125). Mức độ định lượng: chưa đo.
- **Đề xuất:** tính thêm quãng đường tới điểm thất bại/hủy đã ghé (cần có toạ độ + thời điểm ghé), hoặc bỏ chuyến có điểm thất bại khỏi ước lượng nhịp. Chờ duyệt.
- **Ưu tiên:** thấp.

## AUD-002 — Tile server OpenGIS chưa kiểm thật
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026, biết từ review 18/12; báo cáo: DATA_INTEGRATION_REPORT §3)
- **Vị trí:** `scripts/e2e_map/browser.py:3-5,31,57`; `frontend/src/config/mapConfig.js:6` (`OPENGIS_BASE_URL`, mặc định `https://maps.opengis.vn`).
- **Hiện trạng:** docstring ghi máy kiểm thử không truy cập được `maps.opengis.vn`; `page.route("https://maps.opengis.vn/**", handle)` giả lập style/tile; ghi rõ "KHÔNG kiểm được server OpenGIS thật". `docs/danh_gia_ml_dl.md:65` cũng nêu giới hạn truy cập này.
- **Nguyên nhân:** môi trường sandbox không có mạng tới host đó.
- **Ảnh hưởng:** đường dẫn style/tile thật (URL, định dạng, CORS, ghi công) chưa được xác nhận; lỗi chỉ lộ khi chạy thật. Mức độ lỗi thật: chưa kiểm.
- **Đề xuất:** chạy `scripts/e2e_map` (hoặc mở bản đồ thủ công) trên máy có mạng, ghi kết quả vào sổ.
- **Ưu tiên:** trung bình (trước khi demo/bảo vệ).

## AUD-003 — Chạy `tests` + `tests_ext` chung 1 tiến trình: 4 test lỗi
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: evidence §2, IMPROVEMENT_ROADMAP đợt 3)
- **Vị trí:** `backend/tests_ext/test_ext_flow.py:520` (`test_delete_unknown_trip_404`); `backend/tests_ext/test_stability.py:43,59,73`. CI chạy riêng: `.github/workflows/ci.yml:51` (`pytest -q` ở `backend`), `.github/workflows/ci-ext.yml:51` (`pytest tests_ext -c pytest_ext.ini`).
- **Hiện trạng (bằng chứng do controller kiểm cùng ngày 18/12, tôi không chạy lại):** `pytest tests tests_ext` trong một tiến trình lỗi đúng 4 test: `tests_ext/test_ext_flow.py::test_delete_unknown_trip_404`, `tests_ext/test_stability.py::test_login_rate_limit_blocks_repeated_wrong_password`, `::test_login_rate_limit_is_per_account_not_whole_ip`, `::test_gps_rate_limit_blocks_flooding`. Giống hệt trên main cũ a0ba78f (kiểm bằng worktree). Chạy riêng đều qua: tests 403, tests_ext 138 (tại 16e746f).
- **Nguyên nhân:** chưa điều tra (nghi: trạng thái toàn cục dùng chung giữa hai bộ test, vd. bộ đếm rate-limit — chưa kiểm).
- **Ảnh hưởng:** CI xanh vì tách riêng; ai chạy chung sẽ thấy lỗi giả. Độ tin cậy của cách cô lập: chưa kiểm.
- **Đề xuất:** điều tra cô lập (chạy từng cặp file) ở task sau; trong lúc chờ, giữ chạy riêng như README.
- **Ưu tiên:** trung bình.

## AUD-004 — 5 điểm giao mô phỏng nằm giữa sông Sài Gòn
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026, biết từ `docs/danh_gia_ml_dl.md` 5.4; báo cáo: DATA_INTEGRATION_REPORT §4)
- **Vị trí:** `docs/danh_gia_ml_dl.md:156-158` (mục 5.4); nhắc lại `:233` (mục 6.5). Dữ liệu ở `data/`, `gps_data/` (vùng bảo vệ).
- **Hiện trạng:** ORD017, ORD053, ORD058, ORD065, ORD076 nằm giữa sông Sài Gòn, cách bờ 29–101 m (số liệu từ tài liệu, chưa đo lại ở Task 1). Dữ liệu là mô phỏng. Kho `TRIP_101` (10.7691, 106.7064) cũng trên sông 34 m (đã đổi trong code mẫu theo mục 6.5).
- **Nguyên nhân:** bộ sinh dữ liệu rải điểm ngẫu nhiên trong phường ven sông.
- **Ảnh hưởng:** dữ liệu mô phỏng thiếu thực tế; không ảnh hưởng kết quả đã đo theo tài liệu.
- **Đề xuất:** để nguyên (vùng bảo vệ); ghi chú khi trình bày. Chỉ sinh lại nếu được duyệt.
- **Ưu tiên:** thấp.

## AUD-005 — Báo mất toàn bộ tài khoản đăng nhập khi chạy `start.ps1`
- **Mức / Trạng thái:** HIGH (tạm, chờ xác nhận) / ĐANG ĐIỀU TRA (Phát hiện: Lần #1, 18/12/2026, người dùng báo 21:33; báo cáo: DATA_INTEGRATION_REPORT §3)
- **Vị trí:** `backend/logistics_ext/core/db.py:15` (`DEFAULT_DB`, ghi đè bằng env `EXT_DB_PATH` ở dòng 249); `backend/logistics_ext/main.py:29-84` (`bootstrap_*`).
- **Hiện trạng:** người dùng báo 18/12 21:33 mất hết tài khoản. Đã kiểm: DB mặc định `backend/logistics_ext/core/data/logistics_ext.db`, bị gitignore (`.gitignore:29`); chỉ có một `DELETE FROM users` trong mã: `services/fleet_management/shipper_profile_service.py:99-100` (từ chối shipper đang chờ duyệt, theo `user_id`); không có xoá hàng loạt; `start.ps1` chỉ `Remove-Item` marker `.venv\.requirements-*` (dòng 49). `bootstrap_admin` chỉ tạo tài khoản khi có env `EXT_ADMIN_USER`/`EXT_ADMIN_PASSWORD` (main.py:29-36), tương tự staff/demo customer. Đã kiểm (`git show --stat f4d2cf5`, 17/12, PR #34 "bỏ tự động tạo tài khoản nhân viên/demo, chuyển thành tùy chọn"; sửa `main.py`, `start.ps1`, `start.sh`): từ đó không còn tự tạo tài khoản nhân viên/demo. Lưu ý tài liệu lệch mã: `backend/logistics_ext/README.md:5` ghi DB mặc định là `logistics_ext/data/logistics_ext.db`, trong khi mã dùng `logistics_ext/core/data/logistics_ext.db` (`core/db.py:15`; `core/db.py` nằm ở `core/` từ đầu — `git log --follow`, không do Phase 4 dời file). Người kiểm theo README sẽ nhìn nhầm thư mục và thấy "không có DB"; lệnh PowerShell gửi người dùng phải kiểm cả hai thư mục. Chưa kiểm: máy người dùng (không truy cập được).
- **Nguyên nhân:** chưa xác định. Giả thuyết: file DB trên máy người dùng bị thay bằng file mới rỗng (đổi đường dẫn/`EXT_DB_PATH`, chạy từ bản sao khác, hoặc xoá tay), sau đó không có tài khoản tự tạo vì thiếu biến môi trường bootstrap.
- **Ảnh hưởng:** nếu đúng là mất dữ liệu người dùng thì CRITICAL; hiện chưa có bằng chứng nên chưa xếp mức đó.
- **Đề xuất:** chờ kết quả lệnh PowerShell của người dùng (đường dẫn DB thực tế, kích thước/ngày sửa file, giá trị `EXT_DB_PATH`, `EXT_ADMIN_*`); sau đó kết luận hoặc đề xuất cảnh báo/sao lưu — chờ duyệt.
- **Ưu tiên:** cao cho việc xác minh.
- **Đã xử lý (19/12/2026):** giảm thiểu, vẫn **ĐANG ĐIỀU TRA** (chờ bằng chứng từ máy người dùng): `logistics_ext/main.py::log_accounts_status` ghi log đường dẫn tuyệt đối CSDL tài khoản + số tài khoản lúc khởi động, cảnh báo khi 0 tài khoản kèm hướng dẫn `EXT_ADMIN_USER`/`EXT_ADMIN_PASSWORD`; sửa đường dẫn CSDL trong `backend/logistics_ext/README.md` thành `core/data/logistics_ext.db`. Test: `backend/tests_ext/test_startup_accounts_log.py`.


## AUD-006 — API `/api/v1` ghi dữ liệu không cần đăng nhập
- **Mức / Trạng thái:** HIGH / ĐÃ SỬA (b6e062c) (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `backend/app/api/v1/endpoints.py:321` (POST `/gps/ingest`); `backend/app/api/v1/trips.py:153` (POST `/trips`), `:209` (POST `/trips/{id}/reset`), `:183` (GET `/trips`); `backend/app/api/v1/real_routes.py:29` (POST `/routes/compare`); `backend/app/api/v1/endpoints.py:60-65` (POST `/routes/multistop`); `backend/logistics_ext/api/realtime.py:21` (WebSocket, URL thực `/ext/api/ws/trips/{id}` — thuộc `logistics_ext`, không nằm trong 15 route `/api/v1` bên dưới; ghi chú "không yêu cầu đăng nhập" ở docstring dòng 24). Đăng ký router: `backend/app/main.py:104-123`; gắn chung vào cùng ứng dụng ở `backend/logistics_ext/main.py:19` (`from app.main import app`) và `:80` (`app.include_router(router)`); cổng publish `docker-compose.yml:19-20` (`"8000:8000"`).
- **Hiện trạng:** `grep -n "Depends\|Header(" backend/app` chỉ thấy `X-API-Key` ở `DELETE /trips/{id}` (`trips.py:188-201`). `app` có 15 route `/api/v1` (+ `/health` ở `app/main.py:89`); trừ DELETE nói trên, 14 route `/api/v1` còn lại và `/health` không có kiểm tra danh tính. Ngược lại script AST/regex trên `logistics_ext/api/*.py` (chữ ký hàm) cho thấy mọi route `/ext/api` đều có `require(...)`/`current_user` trừ 4 route cố ý công khai: `/auth/register`, `/auth/login`, `/health`, WebSocket. Frontend gọi `ingestGps`/`resetTrip`/`createTrip` qua `API_BASE_URL` (`frontend/src/services/api.js:1`) không kèm token, nên chặn thẳng sẽ làm hỏng trang Theo dõi chuyến.
- **Nguyên nhân:** `app/` là hệ thống ETA có trước phần mở rộng; auth chỉ được thêm cho `/ext/api` (README.md:87 nêu rõ chỉ DELETE dùng khóa tĩnh). `logistics_ext.main` gắn cả hai lên cùng cổng.
- **Ảnh hưởng:** bất kỳ ai tới được cổng 8000 có thể: tạo/đặt lại chuyến bất kỳ, đẩy GPS giả vào chuyến của shipper (làm sai ETA, cảnh báo, và `completed_at` của điểm giao — các điểm này được `/ext/api` đọc lại), kích hoạt tính OSRM/ML tốn tài nguyên (không có rate limit ở `app`; `gps_limiter`/`login_limiter` chỉ áp ở `/ext/api`, `routes.py:8`, `auth.py:6`). Bỏ qua kiểm soát sở hữu tuyến của `/ext/api/routes/{id}/gps` (shipper chỉ gửi GPS cho tuyến của mình, còn `/api/v1/gps/ingest` nhận cho mọi `trip_id`). Việc đoán `trip_id` không cần thiết: GET `/api/v1/trips` (`trips.py:183`) công khai liệt kê mọi chuyến, kể cả `RT-{id}-{6 hex}` của tuyến shipper (`routes_service.py:140`) — chính điều này làm việc bơm GPS giả vào chuyến thật khả thi, củng cố mức HIGH. Chưa kiểm bằng gửi thật (chỉ đọc code); với triển khai chỉ chạy localhost thì rủi ro thấp hơn. Chưa xếp CRITICAL vì chưa có bằng chứng bị khai thác và mặc định chạy local.
- **Đề xuất:** (chờ duyệt) (a) yêu cầu token (hoặc khóa dịch vụ cho thiết bị GPS) cho các route ghi của `app`; (b) hoặc ít nhất đặt rate limit + giới hạn kích thước; (c) ghi rõ trong README rằng cổng 8000 không được mở ra mạng ngoài khi chưa làm (a). Cần cập nhật `frontend/src/services/api.js` kèm token nếu làm (a).
- **Ưu tiên:** cao (trước khi triển khai ngoài máy cá nhân).
- **Đã xử lý (19/12/2026):** middleware ở `backend/logistics_ext/main.py` (`_v1_write_guard`, đặt sau CORS) yêu cầu token hợp lệ (dùng lại `api/deps.current_user`, mọi vai trò) cho mọi POST/PUT/PATCH/DELETE của `/api/v1`, thiếu/sai token → 401; GET vẫn mở; `app/` không đổi (test `tests/` gọi `app.main:app` trực tiếp vẫn chạy). Frontend không cần sửa: mọi lời gọi ghi `/api/v1` đi qua `apiRequest` đã tự gắn token. Test: `tests_ext/test_v1_write_guard.py`. Lưu ý: `DELETE /api/v1/trips/{id}` vẫn cần thêm `X-API-Key` như cũ.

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
- **Vị trí:** `eta_model/inference/route_eta_model.py:110,126` (`except Exception: return None` — có chủ ý, nơi gọi xử lý `None`; ghi để đối chiếu, không tính là lỗi), `:161-162` (chỉ chỗ này nuốt lỗi thật: `except Exception: return {"ratio_clamped": False, "out_of_domain": False, ...}`); `backend/app/api/v1/endpoints.py:122` (`except Exception: route_geo = None`); `osm/routing/candidate_routes.py:61` (OSRM lỗi → `return []`); `backend/app/api/v1/model_info.py:28`; frontend `frontend/src/pages/HomeDashboardPage.jsx:278,281,284` và `frontend/src/main.jsx:264,561` (`.catch(() => {})`).
- **Hiện trạng:** quét toàn bộ `except` ở mã chạy thật (loại trừ test) bằng script đọc file: 21 file Python có `except Exception`/`except:` (11 trong `logistics_ext`); trong `logistics_ext` mọi chỗ đều `logger.exception/warning` hoặc `raise` (kiểm tay các dòng liệt kê) — tốt. Chỉ phần `eta_model/`, `app/`, `osm/` có chỗ im lặng. Đáng chú ý nhất `route_eta_model.py:161`: nếu việc kiểm tra miền dữ liệu bị lỗi bất kỳ, hàm trả `out_of_domain: False, ratio_clamped: False` — tức báo "an toàn" thay vì "không biết". `endpoints.py:122` mất hình học đường mà không log, đáp án vẫn trả 200. Trang chủ nuốt lỗi 3 lời gọi API, KPI hiện 0/rỗng không báo gì.
- **Nguyên nhân:** viết fallback "để không sập" mà không ghi lại.
- **Ảnh hưởng:** lỗi mô hình/OSRM/hình học khó phát hiện (không thấy trong log); cảnh báo ngoài miền huấn luyện có thể biến mất đúng lúc model gặp sự cố. Tần suất xảy ra thực tế: chưa đo.
- **Đề xuất:** (chờ duyệt) thêm `logger.warning/exception` ở các nhánh trên; `route_eta_model.py:161` trả `None`/cờ `unknown` thay vì False; trang chủ hiện thông báo lỗi nhẹ.
- **Ưu tiên:** trung bình.

## AUD-011 — Code chết / chỉ test dùng
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026)
- **Vị trí:** `eta_model/inference/predict_eta.py` (90 dòng; không file `.py` nào import; model `eta_model/models/rf_model_pipeline.joblib` chỉ được nó tham chiếu — `train_pipeline.py:18` ghi `rf_model_pipeline_test.joblib` tên khác); `backend/app/api/v1/endpoints.py:302-312` (`/gps/track`, `deprecated=True`, chỉ trả lại tham số, frontend không gọi — evidence §4.2); `backend/src/delay_risk_detector.py:193,197` (`worst_alert`, `count_by_status`), `backend/src/multistop_optimizer.py:569` (`format_replan_report`), `backend/logistics_ext/core/db.py:341` (`reset_db`) — chỉ test gọi; `frontend/src/components/ui/tabs.jsx` (không file nào import); export không dùng: `refreshCurrentUser` (`authService.js:100`), `getToken` (chỉ dùng nội bộ `api.js`), `RECOMMENDED_COLOR` (`lib/routeColors.js`); `backend/src/reopt_experiment.py` (chỉ `tests/test_reopt_experiment.py`, thử nghiệm độc lập). Tài liệu còn nhắc `predict_eta.py` (cần sửa cùng lúc nếu xoá): `backend/README.md:49`, `docs/migration/current-directory-map.md:62`, `docs/migration/phase-00-baseline.md:52` (grep `predict_eta` trong `*.md` ngoài `audit/`).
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
- **Vị trí:** `backend/logistics_ext/services/tracking/service.py:38-39` (`with db.tx(): sync_after_gps(...)`) → `:75` (`reopt.evaluate_and_maybe_suggest`) → `backend/logistics_ext/services/route_optimization/reopt_service.py:110-112` (`OsrmClient(... max_attempts=2, timeout_s=osrm_timeout_s(5.0))` + `matrices_from_osrm`); `backend/logistics_ext/services/route_optimization/routes_service.py:133,140` (`create_route`: `legacy.create_trip` → `planned_route` gọi OSRM nằm trong `with db.tx()`); `backend/logistics_ext/core/db.py:253,272-295` (`tx()` giữ `RLock` từ `BEGIN IMMEDIATE` đến `COMMIT`; `one/all/execute` cùng khóa này).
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
- **Mức / Trạng thái:** MEDIUM / ĐÃ SỬA (b6e062c) (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §3.2). Liên quan nhưng khác AUD-006 (AUD-006: thiếu xác thực; ở đây: sai lệch dữ liệu giữa hai CSDL).
- **Vị trí:** `backend/app/api/v1/trips.py:153-178,209-213` (`POST /trips`, `POST /trips/{id}/reset`), `backend/app/api/v1/endpoints.py:321-338` (`POST /gps/ingest`); `backend/app/services/trip_state_service.py:290-309` (`reset_trip`); `backend/logistics_ext/services/tracking/service.py:45-60` (`sync_after_gps`: chỉ chuyển điểm `PENDING` → `COMPLETED` theo `resp.completed_stops`); `backend/logistics_ext/adapters/legacy_eta.py:72-79,91-157`; `frontend/src/services/trackingApi.js:2-17` (trang Theo dõi dùng `/api/v1`), `frontend/src/pages/HomeDashboardPage.jsx:353-357` (trang chủ dùng `/ext/api/monitor`).
- **Hiện trạng:** chuyến của tuyến mở rộng (`RT-<route_id>-…`) được tạo trong `trips.db` qua `legacy.create_trip` (`routes_service.py:140`) và nằm cùng kho `trip_state_service` với mọi chuyến `/api/v1` (`GET /api/v1/trips` liệt kê cả chúng; frontend `LiveTrackingPage.jsx:118-119` gọi `listTrips`). Có hai đường ghi vào cùng một chuyến: `/ext/api/routes/{id}/gps` (có đăng nhập, rate limit, cập nhật `route_stops`, `eta_logs`, `delay_alerts`, `gps_locations`, đơn → DELIVERED) và `/api/v1/gps/ingest|trips/{id}/reset` (không đăng nhập — AUD-006; chỉ sửa kho chuyến). `trips.db` và `logistics_ext.db` là hai file SQLite độc lập, không khóa ngoại, không giao dịch chung (`docs/architecture/data-flow.md:113-118` ghi nhận có chủ ý). `sync_after_gps` không bao giờ đưa `route_stops` từ `COMPLETED` về `PENDING`. Không có job đối soát (git grep `reconcile` trong `logistics_ext/` không có kết quả).
- **Nguyên nhân:** hệ ETA gốc có trước và vẫn mở cổng ghi riêng; phần mở rộng "chiếu" trạng thái chuyến sang bảng của nó chỉ ở lúc nhận GPS qua `/ext`.
- **Ảnh hưởng:** (suy ra từ đọc mã, chưa chạy kịch bản): `POST /api/v1/trips/{id}/reset` trên chuyến `RT-*` đưa mọi điểm của kho chuyến về `PENDING`, trong khi `route_stops` vẫn `COMPLETED` và đơn vẫn `DELIVERED` — hai CSDL lệch vĩnh viễn, đường còn lại/ETA tính trên điểm đã giao. `POST /api/v1/gps/ingest` làm điểm hoàn thành trong kho chuyến trước, bản mở rộng ghi `completed_at`/trạng thái đơn muộn tới lần ping `/ext` kế tiếp (hoặc không bao giờ nếu shipper không gửi tiếp). Mất/đổi file `trips.db` (`TRIP_DB_PATH`) trong khi `logistics_ext.db` còn: tuyến `IN_PROGRESS` trỏ tới `trip_id` không còn.
- **Đề xuất:** (chờ duyệt) chọn một chủ sở hữu: cổng ghi `/api/v1` từ chối chuyến có tiền tố `RT-` (hoặc yêu cầu đăng nhập — gộp với AUD-006); hoặc job đối soát `route_stops` ↔ kho chuyến khi khởi động; ghi rõ chủ sở hữu từng loại chuyến trong `docs/architecture/data-flow.md`.
- **Ưu tiên:** trung bình.
- **Đã xử lý (19/12/2026):** chọn chủ sở hữu = `/ext`: cùng middleware trả 409 "Chuyến do hệ thống điều phối quản lý, dùng /ext/api" khi `/api/v1` ghi (gps/ingest, reset, delete) vào chuyến có trong `routes.trip_id`. Adapter `legacy_eta` gọi hàm trực tiếp nên không bị chặn. Chưa làm job đối soát (ngoài phạm vi bản tối thiểu).

## AUD-018 — Tài liệu kiến trúc lệch thực tế sau Phase 4
- **Mức / Trạng thái:** LOW / ĐÃ SỬA (74c035f) (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §2)
- **Vị trí:** `docs/architecture/data-flow.md:13-87` (đường dẫn `services/orders.py`, `routes.py`, `reopt.py`... — tên cũ trước Phase 4, nay là `services/shipment_management/orders_service.py` v.v. — và dòng 55,77,78 "VI PHẠM F-01"); `docs/architecture/backend-architecture.md:8,30,78` ("15 file `services/*.py` hiện tại (flat)", "3/15 file vi phạm F-01"), `:83-88` mục 5 coi dọn F-01 là việc sắp làm; `docs/architecture/target-architecture.md:31-34` (ánh xạ `services/accounts.py` — tên cũ trước Phase 4, nay `services/authentication/service.py`...); `docs/architecture/module-dependencies.md:26` ("đường tắt hiện có ở F-01"); `docs/cau-truc-du-an.md:9,13,42` (`src/` "mô hình, đặc trưng, OSRM, lưu chuyến"; `services/` phẳng; "376 test gốc"; sơ đồ thiếu `osm/`, `ml/`, `docker/`); `docs/extension.md` bảng Phase 5, hàng "Tính đường" chỉ nêu `osm/routing/*`.
- **Hiện trạng:** đối chiếu với mã: `services/` đã tách 7 gói con (Phase 4, `docs/migration/progress.md`), F-01/F-02/F-03/F-04 đã dọn (Phase 3; `git grep` import `app`/`delay_risk_detector`/`trip_tracker`/`osm` trong `logistics_ext/` chỉ còn `adapters/legacy_eta.py` và `main.py:19`), nhưng các tài liệu trên vẫn mô tả cấu trúc cũ ở thì hiện tại. `backend/src` thực có `route_selector`, `multistop_optimizer`, `delay_risk_detector`, `trip_tracker`, `osrm_client`, `reopt_experiment` (không có mô hình/đặc trưng). Số test: 403 (`tests`) + 138 (`tests_ext`) theo evidence §2, không phải 376. `target-architecture.md:52` ghi "15 bảng", `core/db.py` có 19 `CREATE TABLE` (dòng 20-201). Bảng Phase 5 bỏ sót `backend/src/osrm_client.py` (AUD-019). Tài liệu phase-00/01 là ảnh chụp lịch sử, không tính.
- **Nguyên nhân:** Phase 4 (tách gói) và Phase 3 làm sau khi các tài liệu Phase 2 được viết, không cập nhật ngược.
- **Ảnh hưởng:** người đọc mới (kể cả hội đồng chấm) tìm file không có và tin còn vi phạm đã sửa. Không ảnh hưởng chạy.
- **Đề xuất:** (chờ duyệt, chỉ sửa tài liệu) thêm dòng "Trạng thái: đã áp dụng tới Phase 4 ngày 18/12/2026" hoặc cập nhật tên đường dẫn; sửa mô tả `src/`, số test, sơ đồ thư mục.
- **Ưu tiên:** thấp (làm trước khi nộp/bảo vệ).
- **Đã xử lý (19/12/2026):** thêm khối "Trạng thái (19/12/2026): đã áp dụng tới Phase 4" ở 4 tài liệu `docs/architecture/*`; `docs/cau-truc-du-an.md` sửa mô tả `src/`, `services/` (8 gói), thêm `osm/`, `osrm/`, `docker/`, số test 403+138 (18/12); `target-architecture.md` 15→19 bảng; `docs/extension.md` bảng Phase 5 nêu cả hai client OSRM.


## AUD-019 — Hai client OSRM ở runtime với chính sách khác nhau
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: ARCHITECTURE_REVIEW §3.3)
- **Vị trí:** `osm/routing/osrm_cache.py:59-75` + `osm/routing/route_service.py:44-47` + `osm/routing/candidate_routes.py:35,60` (thư viện `requests`, cache trong tiến trình, timeout 10–15 s; dùng bởi ETA `realtime_eta_service.py:39`, replay `trip_replay_service.py:19`, so sánh tuyến `osrm_adapter.py:6`); `backend/src/osrm_client.py:22-23,59-64,80-95,167-174` (`urllib`, `max_attempts`, `backoff_s`, không cache; dùng bởi multistop và reopt qua shim `app/services/osrm_client.py`); `osm/routing/matrix_service.py:26`, `remaining_route_service.py:21` (`requests`, chỉ `scripts/` gọi).
- **Hiện trạng:** (đã grep lại sau review cuối: vị trí, timeout 10–15 s/5 s và danh sách nơi gọi khớp mã; `matrix_service`/`remaining_route_service` chỉ `scripts/check_*.py` gọi) hai đường runtime độc lập: (a) `osm/routing` — có cache LRU theo tọa độ làm tròn 4 chữ số (~11 m), không retry; (b) `src/osrm_client` — retry + backoff, không cache. Chung `OSRM_BASE_URL` (a: `osrm_config.py:14-16`; b: `osrm_client.py:29`) và biến timeout `OSRM_TIMEOUT_S` nhưng mặc định khác nhau (a: 10/15 s; b: 5 s trong reopt). Hai module `matrix_service`/`remaining_route_service` là bản thứ ba, chỉ script dùng.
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

## AUD-021 — Đơn `IN_DELIVERY` không có lối thoát khi xe hỏng / shipper bị khóa
- **Mức / Trạng thái:** HIGH / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Exception, §Delivery)
- **Vị trí:** `backend/logistics_ext/services/shared/lifecycle.py:15-21` (`TRANSITIONS`: `IN_DELIVERY → {DELIVERED, FAILED}` và `ASSIGNED → {IN_DELIVERY, CANCELLED}`, không có cạnh quay về `CONFIRMED`); `routes_service.py:113,302` (`create_route`/`add_order_to_route` chỉ nhận đơn `CONFIRMED`); `routes_service.py:265-282` (`fail_stop` chỉ cho vai `shipper` sở hữu tuyến); `orders_service.py:152-161` (`cancel_assigned_stop`: tuyến đã chạy → 409); `risk_management/exceptions_service.py:6-10` (docstring: "nhân viên thực hiện thủ công (gán shipper/xe khác cho các đơn còn lại)"); `decision_support/simulation_service.py:14-15,211` ("đổi shipper/xe" ghi là CHƯA làm; "rút đơn khỏi xe đang chạy … qua báo sự cố + nhân viên xử lý thủ công"); không có route nào hủy/đổi shipper của tuyến (`api/routes.py`: chỉ create, multi-vehicle, list/get, eta-history, start, gps, fail, add-order).
- **Hiện trạng:** thăm dò chạy thật (`probes/test_probe.py::test_p1_breakdown_deadend`, `::test_p3_locked_shipper`; fixture của `tests_ext`, OSRM tắt): shipper báo `VEHICLE_BREAKDOWN` giữa tuyến → xe thành `MAINTENANCE`, đơn còn lại vẫn `IN_DELIVERY`; nhân viên hủy đơn → 409, gán đơn cho shipper khác → 409, thêm vào tuyến khác → 409. Khóa tài khoản shipper đang giao (`/shippers/{id}/lock` → 200): đơn vẫn `IN_DELIVERY`, tuyến `IN_PROGRESS`, shipper vẫn `BUSY`; hủy → 409, gán lại → 409; shipper bị khóa không đăng nhập được nên không tự báo thất bại được. Lối thoát duy nhất: chính shipper báo thất bại từng điểm → đơn `FAILED` (trạng thái cuối, khách phải tạo đơn mới). Test hiện có chỉ ghim "xe hỏng → MAINTENANCE + tạo đề xuất" (`tests_ext/test_ext_flow.py:737`), không ghim việc xử lý tiếp.
- **Nguyên nhân:** vòng đời chỉ đi một chiều; tài liệu mã giả định có thao tác điều phối thủ công nhưng API chưa cung cấp.
- **Ảnh hưởng:** kịch bản vận hành điển hình (xe hỏng, shipper nghỉ/bị khóa giữa chuyến) làm đơn kẹt `IN_DELIVERY`, nhân viên không xử lý được qua hệ thống. Ca xe hỏng còn lối thoát: shipper báo thất bại từng điểm (đơn thành `FAILED`, tuyến `COMPLETED`, shipper về `AVAILABLE` — đã thăm dò), nên chỉ mất đơn, không kẹt shipper. Ca khóa shipper đang giao mới kẹt hẳn (đơn `IN_DELIVERY`, shipper `BUSY`, không ai báo được), chỉ sửa trực tiếp CSDL. Tần suất thực tế: chưa đo (dữ liệu mô phỏng).
- **Đề xuất:** (chờ duyệt) thêm thao tác nhân viên "hủy/ngắt tuyến": đơn chưa giao → về `CONFIRMED` (hoặc cạnh `IN_DELIVERY → CONFIRMED` có ghi lý do, có audit), điểm `CANCELLED`, trả shipper `AVAILABLE`; cho nhân viên đánh dấu điểm thất bại thay shipper. Sửa docstring nếu chưa làm.
- **Ưu tiên:** cao.

## AUD-022 — Xe chạy ngang điểm giao (≤150 m, 1 lần GPS) là tự động `DELIVERED`
- **Mức / Trạng thái:** HIGH / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Delivery, §GPS)
- **Vị trí:** `backend/app/services/stop_rules.py:9` (`STOP_ARRIVAL_RADIUS_M = 150.0`); `backend/app/services/trip_state_service.py:379-401` (khoảng cách đoạn [ping trước → ping này] tới điểm ≤ bán kính ⇒ `COMPLETED`, không xét thời gian dừng/tốc độ); `backend/logistics_ext/services/tracking/service.py:50-58` (điểm `COMPLETED` ⇒ `set_order_status(... "DELIVERED", "Xe đã tới điểm giao")` + thông báo khách "Giao hàng thành công"); `routes_service.py:271` (`fail_stop` chỉ nhận điểm `PENDING`).
- **Hiện trạng:** thăm dò (`probes/test_probe.py::test_p2_drive_by`): điểm giao (10.7790, 106.7020), một ping tại (10.7800, 106.7020) (~110 m, 40 km/h) → `completed_stops=['ORD000001']`, đơn `DELIVERED`, khách nhận "Giao hàng thành công"; shipper báo thất bại sau đó → 409. Không có bước xác nhận của shipper/khách, không bằng chứng giao (ảnh/chữ ký/mã), không có thời gian dừng tối thiểu; `service_s` chỉ dùng cho ETA. Docs ghi bán kính là "giữ nguyên giá trị nhóm đã chọn" (`stop_rules.py:8`); các số đo ở `docs/danh_gia_ml_dl.md` §5.2 là trên GPS mô phỏng. Ngoài ra `route_stops.completed_at` ghi giờ máy chủ (`tracking/service.py:53`) còn `trip["stops"][].completed_at` ghi giờ GPS (`trip_state_service.py:398`): hai mốc giao khác nhau khi GPS gửi bù trễ.
- **Nguyên nhân:** "đã tới" (địa lý) được coi là "đã giao" (nghiệp vụ); 150 m phủ cả tòa nhà/hẻm lân cận ở đô thị.
- **Ảnh hưởng:** đơn bị đánh dấu giao thành công khi chưa giao (xe đi ngang, kẹt xe gần đó), khách nhận thông báo sai, KPI đúng giờ/giao thành công sai, không sửa được (không có thao tác hoàn tác). Mức sai thực tế: chưa đo (chưa có GPS thật).
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ `app/`) tách "đã tới" khỏi "đã giao": tới → trạng thái `ARRIVED`, shipper xác nhận giao (hoặc dừng ≥ N giây trong bán kính nhỏ hơn); cho phép sửa trong thời gian ngắn.
- **Ưu tiên:** cao.

## AUD-023 — Cảnh báo trễ chỉ xét điểm kế tiếp; định nghĩa "trễ" lệch giữa các nơi
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §ETA, §Real-time Monitoring)
- **Vị trí:** `backend/logistics_ext/services/tracking/service.py:60-70` (chỉ `next_order` được `update_alert`); `realtime_eta_service.py:364` (`delay_risk` theo điểm kế tiếp), `:187-210` (`stop_etas[].delay_risk` có tính cho mọi điểm nhưng không tạo cảnh báo); `app/services/realtime_eta_service.py:47` (`AT_RISK_BUFFER_MIN = 5`) so với `logistics_ext/core/config.py:12` (`REOPT_AT_RISK_BUFFER_S = 600`); `reopt_service.py:107` (`GeoStop(..., 0.0, deadline_s)` → `service_s = 0`) so với `src/delay_risk_detector.py:3-4` (ETA = "đến nơi + thời gian dừng").
- **Hiện trạng:** thăm dò (`probes/test_probe.py::test_p5_downstream_alert`): tuyến 2 điểm, điểm 2 hạn sau 120 s nhưng cách ~8 km: sau 1 ping, `stop_etas` = [on_time, **late**] nhưng `/alerts` rỗng, `delay_risk` tổng = `on_time`, không có đề xuất tính lại. Cảnh báo đơn chỉ xuất hiện khi điểm 2 trở thành điểm kế tiếp (lúc xe đã đi tới đó). Đề xuất tính lại có xét mọi điểm (`assess`) nhưng chỉ tạo khi tìm được thứ tự tốt hơn (`res.adopted`) — nếu không có thứ tự tốt hơn thì không có tín hiệu nào. Ba nơi dùng ba quy ước: cảnh báo = giờ đến vs hạn, đệm 5 phút; reopt = ETA không cộng thời gian dừng, đệm 10 phút; `docs` của detector = giờ giao xong.
- **Nguyên nhân:** cảnh báo cũ (một điểm) giữ nguyên, phần nhiều điểm bổ sung sau nhưng chưa nối vào `delay_alerts`.
- **Ảnh hưởng:** điều phối viên nhận cảnh báo muộn cho điểm phía sau (mất cơ hội báo khách/đổi tuyến sớm); cùng một đơn có thể "sắp trễ" ở màn này nhưng "đúng giờ" ở màn khác.
- **Đề xuất:** (chờ duyệt) mở/đóng `delay_alerts` cho mọi điểm PENDING theo `stop_etas`; thống nhất một ngưỡng đệm và một định nghĩa ("đến nơi" hoặc "giao xong") ở một hằng số; truyền `service_s` thật vào `GeoStop`.
- **Ưu tiên:** trung bình.

## AUD-024 — Tuyến > 5 điểm không được tối ưu (im lặng) và không có đề xuất tính lại
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Route Optimization, §Multi-stop)
- **Vị trí:** `backend/logistics_ext/core/config.py:6` (`MAX_OPTIMIZE_STOPS = 5`); `backend/app/api/v1/trips.py:30` (`MAX_STOPS_PER_TRIP = 20`); `adapters/legacy_eta.py:160-162` (`optimize_sequence` trả `None` khi > 5 điểm); `routes_service.py:119-125` (không báo gì, chỉ `optimized=0`); `vrp_service.py:66` (`group_size = min(max_stop, …)` với `max_stop = max_stops_per_trip() = 20`, vẫn gọi `create_route(optimize=True)`); `backend/src/delay_risk_detector.py:238-239` (blocker "còn N đơn, vượt giới hạn 5"), `src/multistop_optimizer.py:51,320` (vét cạn hoán vị, `MAX_STOPS = 5`).
- **Hiện trạng:** thăm dò (`probes/test_probe.py::test_p7_over5`): 6 đơn, `optimize=true` → `optimized = 0` (giữ thứ tự nhập), 3 đơn → `optimized = 1`. Tuyến 6–20 điểm: thứ tự = thứ tự nhập tay (hoặc góc quét ở VRP), tính lại không bao giờ được cho phép khi còn > 5 điểm (kể cả `new_order`, `vehicle_breakdown`). `docs/extension.md` ghi giới hạn 5 điểm của bộ tối ưu; API/giao diện không cảnh báo khi người dùng đặt `optimize=true` cho tuyến lớn. Kết quả số liệu ở `docs/danh_gia_ml_dl.md` là đo trên mô phỏng (≤ 5 điểm).
- **Nguyên nhân:** bộ tối ưu của hệ gốc dùng vét cạn (≤ 5! hoán vị), trong khi lớp mở rộng cho phép tuyến dài hơn.
- **Ảnh hưởng:** giao hàng đô thị thường > 5 điểm/chuyến: tính năng tối ưu tuyến và tính lại gần như không có tác dụng ở quy mô thực, nhưng giao diện/API vẫn nhận cờ `optimize`. Không sai kết quả (thứ tự vẫn hợp lệ), chỉ kém hiệu quả và dễ gây hiểu nhầm.
- **Đề xuất:** (chờ duyệt) ít nhất trả cảnh báo "không tối ưu: > 5 điểm" trong phản hồi tạo tuyến; về dài hạn thay vét cạn bằng heuristic (nearest-neighbour + 2-opt) cho tuyến lớn; ghi giới hạn vào README.
- **Ưu tiên:** trung bình.

## AUD-025 — Kiểm tải trọng / vùng cấm bị bỏ qua trong nhiều trường hợp; xe `MAINTENANCE` vẫn nhận tuyến
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Fleet, §Transportation)
- **Vị trí:** `backend/logistics_ext/services/route_optimization/routes_service.py:20-43` (`_check_capacity`: `if not vehicle or capacity_kg is None: return`), `:46-58` (`_check_restricted_zones`: `if not vehicle: return`), `:106` (chỉ kiểm `shippers.status`, không kiểm `vehicles.status`); `schemas/orders.py:11` (`weight_kg` mặc định 0.0); `fleet_management/vehicles_service.py:49-65` (`status`/`capacity_kg` đổi tự do, `COALESCE` không cho xoá giá trị); `risk_management/exceptions_service.py:80` (đặt `MAINTENANCE`, `resolve_exception` `:95-107` không hoàn trả); `fleet_management/zones_service.py:91-106` (chỉ khoảng cách tới tâm vùng, không có khung giờ).
- **Hiện trạng:** thăm dò (`probes/test_probe.py::test_p4_no_vehicle_capacity` và `::test_p1_breakdown_deadend` cho xe `MAINTENANCE`): shipper chưa gán xe nhận tuyến chứa đơn 90.000 kg → 201; sau sự cố xe hỏng và kết thúc tuyến, shipper có xe `MAINTENANCE` vẫn nhận tuyến mới → 201. Đơn không khai cân (mặc định 0) không bao giờ chạm trần tải. Test hiện có ghim đúng hành vi bỏ qua "khi không có dữ liệu" (`tests_ext/test_fleet_and_shippers.py:111`). Vùng cấm chỉ kiểm điểm giao và kho, không kiểm đường đi, và không có thời gian trong ngày (docstring `zones_service.py:3-4` nói "giờ cao điểm").
- **Nguyên nhân:** thiết kế "thiếu dữ liệu thì bỏ qua" để không chặn người dùng; xe và shipper là hai thực thể gán lỏng (`shippers.vehicle_id` tự khai khác `vehicles`).
- **Ảnh hưởng:** ràng buộc tải/vùng cấm — điểm mạnh được quảng bá của phần Fleet — chỉ có hiệu lực khi nhân viên nhập đủ dữ liệu; xe hỏng vẫn được xếp việc.
- **Đề xuất:** (chờ duyệt) cảnh báo (không nhất thiết chặn) khi tạo tuyến cho shipper chưa có xe/xe không khai tải/đơn không khai cân; chặn xe `MAINTENANCE`/`INACTIVE`; hiển thị trạng thái này cho nhân viên khi chọn shipper.
- **Ưu tiên:** trung bình.

## AUD-026 — Trang giao thông hiển thị 100% dữ liệu mô phỏng mà không gắn nhãn
- **Mức / Trạng thái:** MEDIUM / ĐÃ SỬA (74c035f) (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Traffic Integration)
- **Vị trí:** `backend/app/api/v1/endpoints.py:243` (`df[df['observation_level'] == 'segment']`), `:217` (`source = "TRAFFIC_OBSERVATIONS_CSV"`), `:254-269` (không có `is_simulated`/`data_source` trong phản hồi); `frontend/src/pages/TrafficDashboard.jsx:217-218` (hiện "Nguồn dữ liệu: TRAFFIC_OBSERVATIONS_CSV"); `data/traffic_observations.csv` (vùng bảo vệ).
- **Hiện trạng:** đọc CSV bằng pandas (chỉ đọc): `observation_level = segment` có 2.964 dòng, tất cả `is_simulated = 1`, `data_source = simulated`; 741 dòng `route` (đo thủ công) bị loại ngay bởi bộ lọc của endpoint. Tức mọi số liệu tốc độ theo đoạn/khung giờ trên trang là mô phỏng. Evidence 18/12 §5.2 ghi "80% mô phỏng" tính trên cả file; phần endpoint thực sự phục vụ là 100%. Ngoài trang này, ETA không dùng nguồn giao thông trực tiếp: `traffic_delay_warning` chỉ là ngưỡng tốc độ < 10 km/h cộng 4 phút (`realtime_eta_service.py:43-44,290-293`), hệ số kẹt xe lấy từ mô hình theo giờ trong ngày; TomTom chỉ dùng ở script thu thập/huấn luyện offline (grep `tomtom` trong `backend/app`, `logistics_ext` không có).
- **Nguyên nhân:** endpoint dựng từ dữ liệu có sẵn; chưa có trường nguồn trong hợp đồng API.
- **Ảnh hưởng:** người xem (giảng viên, điều phối) có thể coi đây là tình trạng giao thông thật; "Traffic Integration" thực chất là bảng thống kê tĩnh mô phỏng + hệ số theo giờ.
- **Đề xuất:** (chờ duyệt) thêm `is_simulated`/`data_source` vào phản hồi và nhãn "Mô phỏng" trên trang (như badge ở `LiveTrackingPage.jsx:676`); đổi tên "Traffic Integration" trong tài liệu cho đúng hoặc nối nguồn trực tiếp.
- **Ưu tiên:** trung bình (trước khi trình bày).
- **Đã xử lý (19/12/2026):** `/traffic/summary` (`backend/app/api/v1/endpoints.py`) trả thêm `is_simulated`, `simulated_ratio`, `data_source` (`simulated`/`mixed`/`measured`/`none`) tính trên tập đang trả về; `TrafficDashboard.jsx` hiện khung "Dữ liệu mô phỏng: N% bản ghi…". Test: `backend/tests/test_traffic_summary_source.py`, `frontend/src/pages/__tests__/TrafficDashboard.test.jsx`. Phần "đổi tên Traffic Integration"/nối nguồn trực tiếp chưa làm; ghi ở `docs/data-notes.md` §8.


## AUD-027 — `create_route` kiểm điều kiện ngoài giao dịch: một shipper có thể nhận 2 tuyến
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Transportation)
- **Vị trí:** `backend/logistics_ext/services/route_optimization/routes_service.py:102-125` (kiểm shipper `AVAILABLE`, đơn `CONFIRMED`, tải, vùng cấm, rồi `optimize_sequence` gọi OSRM — tất cả ngoài `db.tx()`), `:133` (`with db.tx()` chỉ bọc phần ghi); `core/db.py:273-290` (`tx()` giữ khóa chỉ trong khối ghi). Tương tự `add_order_to_route` `:296-306` kiểm trước `:308` ghi.
- **Hiện trạng:** tái hiện có điều kiện (`probes/test_race.py::test_race`): hai luồng gọi `POST /routes` cho cùng shipper với 2 tập đơn khác nhau, `optimize_sequence` được chèn trễ 0,5 s để mô phỏng độ trễ OSRM → cả hai 201, `GET /routes` thấy hai tuyến `PLANNED` cùng `shipper_id = 1`. Cửa sổ race = thời gian gọi OSRM (tối đa vài giây khi OSRM chậm). Nếu hai luồng cùng một đơn thì lần hai bị `set_order_status` từ chối 409 (an toàn), nhưng kiểm tải trọng tổng không thấy đơn của luồng kia. Một nhân viên gọi tuần tự không gặp.
- **Nguyên nhân:** các kiểm tra "đọc rồi quyết định" không nằm trong cùng giao dịch `BEGIN IMMEDIATE` với phần ghi.
- **Ảnh hưởng:** shipper bận 2 tuyến (cùng thiết bị GPS), hoàn tất tuyến này đặt shipper `AVAILABLE` khi tuyến kia còn chạy; vượt tải gộp. Xác suất thực tế thấp (cần 2 nhân viên cùng lúc), chỉ 1 worker nên không có race giữa tiến trình.
- **Đề xuất:** (chờ duyệt) dời các kiểm tra vào trong `db.tx()` (gọi OSRM trước, kiểm lại và ghi trong giao dịch), hoặc ràng buộc duy nhất "một tuyến PLANNED/IN_PROGRESS mỗi shipper" ở mức CSDL (chạm schema — cần duyệt).
- **Ưu tiên:** trung bình (xác suất thấp, hậu quả vừa).

## AUD-028 — Quản lý sự cố: báo trùng, không nối với giao thất bại, không hoàn trả khi xử lý
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: BUSINESS_LOGIC_REVIEW §Exception)
- **Vị trí:** `backend/logistics_ext/services/risk_management/exceptions_service.py:49-92` (`report_exception`: không kiểm sự cố cùng loại/cùng tuyến đang mở; mỗi lần `notify_staff` cho mọi nhân viên), `:70-72` (loại `WRONG_ADDRESS`, `CUSTOMER_UNAVAILABLE`, `CAPACITY_VIOLATION`, `MISSED_WINDOW` chỉ ghi + thông báo), `:95-107` (`resolve_exception` chỉ đổi cột `status`); `routes_service.py:265-282` (`fail_stop` — luồng giao thất bại riêng, lý do tự do, không tạo bản ghi `exceptions`); `api/exceptions.py` (không có client UI: evidence §4.2).
- **Hiện trạng:** hai cơ chế song song cho cùng sự kiện ("khách vắng"): báo thất bại (`FAILED`, đơn cuối) và báo sự cố (chỉ ghi chú); không cái nào gọi cái kia. Báo `GPS_LOST` hoàn toàn thủ công — không có phát hiện mất GPS tự động (không có kiểm tra "lần GPS cuối quá N phút" trong `logistics_ext`, grep `last_timestamp` chỉ dùng để hiển thị). Đề xuất `resolve` không hoàn trả xe `MAINTENANCE` (AUD-025).
- **Nguyên nhân:** sự cố được thêm sau như nhật ký + thông báo, chưa là một phần của máy trạng thái đơn/tuyến.
- **Ảnh hưởng:** nhiễu thông báo khi shipper báo lặp; dữ liệu sự cố không dùng để thống kê/quyết định; không có tín hiệu sớm khi xe mất GPS. Không sai dữ liệu chính.
- **Đề xuất:** (chờ duyệt) chống trùng (cùng route+loại+đơn đang `OPEN`), nối `WRONG_ADDRESS/CUSTOMER_UNAVAILABLE` với `fail_stop`, cảnh báo "mất GPS > N phút" từ `/monitor`.
- **Ưu tiên:** thấp.

## AUD-029 — Trang chủ: bộ lọc thời gian không lọc dữ liệu, số liệu dự phòng cứng hiển thị như thật
- **Mức / Trạng thái:** MEDIUM / ĐÃ SỬA (74c035f) (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #11)
- **Vị trí:** `frontend/src/pages/HomeDashboardPage.jsx:48-52` (`RANGE_OPTIONS`: `factor` 1,0/0,96/0,92, `target` 28/27/26), `:307-309` (tốc độ TB), `:313-319` (biểu đồ, mảng dự phòng `[31,18,26,16,24,34]`), `:329-333` (R1/R2/R3 dự phòng 24,5/21,2/27,8), `:476` (`trafficRows.length || 18`), `:360-380` (4 điểm "minh hoạ" cho khách/shipper).
- **Hiện trạng:** `listTrips()` và `getTrafficSummary({})` gọi không tham số (`:276-279`) nên không có lọc theo khoảng thời gian; chọn "7 ngày"/"30 ngày" chỉ nhân tốc độ với 0,96/0,92 và đổi đường mục tiêu. Khi API lỗi/rỗng, `.catch(() => {})` (đã biết AUD-010) rồi dùng số cứng, vẫn hiện như số thật, không nhãn.
- **Nguyên nhân:** dữ liệu mẫu cho giao diện chưa được thay bằng truy vấn theo khoảng thời gian.
- **Ảnh hưởng:** người xem tin rằng tốc độ hành lang thay đổi theo khoảng thời gian; số liệu trình bày không trung thực. Nguồn tốc độ đã là mô phỏng (AUD-026).
- **Đề xuất:** (chờ duyệt) bỏ bộ lọc hoặc cho API lọc theo ngày; hiện "—"/nhãn "mô phỏng" thay vì số dự phòng; nhãn bản đồ minh hoạ cho khách/shipper.
- **Ưu tiên:** trung bình (trước khi trình bày).
- **Đã xử lý (19/12/2026):** API không lọc theo ngày nên bỏ bộ lọc Hôm nay/7/30 ngày cùng hệ số 1,0/0,96/0,92 và đường mục tiêu cứng; bỏ mảng/số dự phòng (31,18,… / 24,5, 21,2, 27,8 / 18 đoạn). API lỗi hoặc rỗng: hiện "Chưa có dữ liệu"/"—"; có dữ liệu mô phỏng thì ghi "dữ liệu mô phỏng"; bản đồ khách/shipper ghi "Bản đồ minh hoạ". Test: `frontend/src/pages/__tests__/HomeDashboardPage.test.jsx`. Giao diện sẽ được thiết kế lại ở đợt UX/UI sau.


## AUD-030 — Không có client gửi GPS thật
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #6)
- **Vị trí:** `backend/logistics_ext/web/shipper.js:15,32-48` (nút "Mô phỏng chạy theo đường dự kiến" phát lại `GET /api/v1/trips/{id}/replay`); `frontend/src/pages/LiveTrackingPage.jsx:207-237` (phát lại), `:240-262` (nhập tay lat/lng/tốc độ).
- **Hiện trạng:** grep `geolocation` trong `frontend/src` và `backend/logistics_ext/web` không có kết quả; không có ứng dụng/thiết bị trong repo gọi `POST /ext/api/routes/{id}/gps` với vị trí thật. Toàn bộ ETA/cảnh báo được chạy bằng GPS tổng hợp (cũng nêu ở evidence §5.1; `trips.py:119` mặc định `simulated: true`). Chưa kiểm: có thiết bị/ứng dụng ngoài repo hay không.
- **Nguyên nhân:** đề tài tập trung mô hình ETA và API; phần thiết bị chưa làm.
- **Ảnh hưởng:** chưa chứng minh được hệ thống chạy với vị trí thật (nhiễu, mất sóng, tần suất); số đo độ chính xác chỉ trên mô phỏng.
- **Đề xuất:** (chờ duyệt) trang shipper gửi vị trí bằng `navigator.geolocation` (HTTPS/localhost), có chỉnh tần suất; hoặc ghi rõ giới hạn khi trình bày.
- **Ưu tiên:** trung bình.

## AUD-031 — Khách không thấy ETA, không được báo nguy cơ trễ
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #8)
- **Vị trí:** `backend/logistics_ext/services/risk_management/alerts_service.py:44` (`notify_staff`, không báo khách); `backend/logistics_ext/services/shipment_management/orders_service.py:62-77` (`get_order` chỉ trả `route_id/seq/stop_status`); `backend/logistics_ext/web/customer.js` (không có ETA — grep `eta` = 0).
- **Hiện trạng:** ETA từng điểm đã tính (`stop_etas`) nhưng chỉ nhân viên thấy; khách chỉ nhận thông báo tuyến bắt đầu/giao xong/thất bại.
- **Nguyên nhân:** mục tiêu đề tài là điều phối viên; phía khách chưa làm.
- **Ảnh hưởng:** khách không biết giờ đến dự kiến và không được báo trước khi trễ; giá trị ETA không tới người nhận.
- **Đề xuất:** (chờ duyệt) trả `eta_min`/giờ dự kiến cho khách sở hữu đơn và gửi thông báo khi mở cảnh báo `late`.
- **Ưu tiên:** thấp (ngoài trọng tâm điều phối).

## AUD-032 — Đơn `FAILED` là trạng thái cụt; thiếu bằng chứng giao
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #8, #9)
- **Vị trí:** `backend/logistics_ext/services/shared/lifecycle.py:20` (`"FAILED": set()`); `backend/logistics_ext/services/route_optimization/routes_service.py:265-275` (`fail_stop`, `reason` chuỗi tự do).
- **Hiện trạng:** sau thất bại không có chuyển trạng thái (giao lại/hoàn kho); grep `redeliver|reschedule|retry_delivery` rỗng; không trường ảnh/chữ ký/mã xác nhận (grep `photo|signature|proof` không khớp ở `logistics_ext` ngoài `audit_service.py`). Nhân viên phải tạo đơn mới thủ công. (Một phần đã nêu "gap" ở BUSINESS_LOGIC_REVIEW; chưa có mã.)
- **Nguyên nhân:** vòng đời chỉ mô hình hóa đường thuận.
- **Ảnh hưởng:** giao thất bại (khách vắng, sai địa chỉ) là tình huống thường gặp ở giao đô thị, nhưng đơn thành ngõ cụt; lý do không chuẩn nên không thống kê được; không chứng minh được đã giao (liên quan AUD-022).
- **Đề xuất:** (chờ duyệt) trạng thái `RETURNING`/đặt lại `CONFIRMED` có giới hạn lần thử; danh mục lý do chuẩn (nối AUD-028); trường xác nhận giao.
- **Ưu tiên:** trung bình.

## AUD-033 — Chức năng điều phối có API nhưng không giao diện nào
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #4, #10)
- **Vị trí:** API: `backend/logistics_ext/api/` (reopt: `/routes/{id}/reopt-suggestions` + `approve`/`reject`; `/routes/{id}/exceptions`, `/exceptions`, `/exceptions/{id}/resolve`; `/audit-log`; `/routes/{id}/eta-history`). Giao diện: `frontend/src`, `backend/logistics_ext/web/*.js` (không có).
- **Hiện trạng:** đối chiếu evidence §4.2 và grep lại cả hai UI hôm nay: `reopt`, `exceptions`, `audit-log`, `eta-history` không xuất hiện ở `frontend/src` lẫn `web/*.js`. Hệ thống gửi thông báo "Có đề xuất tính lại" cho nhân viên nhưng không có nơi duyệt; xe hỏng/sự cố chỉ báo được bằng gọi API. (UI tĩnh `staff.js` có what-if `simulate`, danh sách cảnh báo; React không có trang tuyến/đơn/cảnh báo.)
- **Nguyên nhân:** giao diện React tập trung phân tích/quản trị; UI tĩnh chỉ phủ luồng chính.
- **Ảnh hưởng:** bước "xử lý" sau cảnh báo trễ (đề xuất tính lại) và quản lý sự cố không dùng được bằng giao diện; các API đó (có test) không được kiểm trong thao tác thật.
- **Đề xuất:** (chờ duyệt) màn hình đề xuất tính lại (xem thứ tự cũ/mới, duyệt/từ chối), màn sự cố + nhật ký, biểu đồ ETA theo thời gian.
- **Ưu tiên:** cao nhất trong nhóm thiếu chức năng (P1-2 ở FEATURE_GAP_REPORT).

## AUD-034 — Không có vòng phản hồi chất lượng ETA/cảnh báo; mô hình rủi ro tắt mặc định
- **Mức / Trạng thái:** MEDIUM / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: FEATURE_GAP_REPORT §1 #5, #11)
- **Vị trí:** `backend/logistics_ext/services/tracking/service.py:63` (ghi `eta_logs`); `routes_service.py:224-234` (`eta_history`, chỉ đọc lại thô); `backend/logistics_ext/ml/risk_model/data.py:17` (`EXT_RISK_MODEL` mặc định `0`); `docker-compose.yml:21-28` (không đặt biến); `backend/logistics_ext/data/.gitignore:3` (`risk_model.joblib`).
- **Hiện trạng:** `eta_logs` và `route_stops.completed_at` được ghi nhưng không có phép so ETA dự báo với giờ giao thực, không KPI đúng giờ/trễ/thất bại (grep `kpi|on_time_rate|statistics|/stats|/reports` ở backend rỗng; grep `mae|accuracy` trong `logistics_ext` chỉ ở `ml/risk_model/`). Mô hình phân vị cảnh báo trễ chỉ bật khi có biến môi trường và file không theo dõi git; docs ghi "mặc định tắt" và huấn luyện trên GPS mô phỏng (`__init__.py:8`).
- **Nguyên nhân:** giai đoạn hiện tại đánh giá ngoại tuyến trên dữ liệu mô phỏng.
- **Ảnh hưởng:** khi vận hành thật không biết ETA/cảnh báo đúng hay sai; không có dữ liệu để hiệu chỉnh (`REOPT_*` là giá trị "minh hoạ", `core/config.py:9-10`) hoặc huấn luyện lại; tính năng cảnh báo "có xét bất định" thực tế không chạy ở bản mặc định.
- **Đề xuất:** (chờ duyệt) báo cáo ETA vs thực tế theo tuyến/khung giờ + KPI; ghi rõ trạng thái bật/tắt mô hình rủi ro trong tài liệu trình bày hoặc đóng gói quy trình huấn luyện.
- **Ưu tiên:** trung bình (sau khi có GPS thật — AUD-030).

## AUD-035 — Hồ sơ dữ liệu lệch thực tế; pipeline GPS mô phỏng không chạy lại được
- **Mức / Trạng thái:** MEDIUM / ĐÃ SỬA MỘT PHẦN (74c035f) (Phát hiện: Lần #1, 18/12/2026; báo cáo: DATA_INTEGRATION_REPORT §1.5)
- **Vị trí:** `data/data_dictionary.xlsx` (sheet `Tu_dien_du_lieu`); `gps_data/reports/data_quality_report.md:3,27,207`; `gps_data/scripts/gps_simulator.py:330-331` (`build` đọc `PROCESSED / "traffic_observations.csv"`), `gps_data/scripts/traffic_summary.py:121`; `gps_data/processed/` (chỉ có `delivery_orders.csv`, `traffic_summary.csv`).
- **Hiện trạng:** (1) pandas đọc từ điển: 20 cột; 6 cột không có trong `data/trips_history.csv` (`time_slot_label`, `osrm_est_duration_min`, `actual_duration_min`, `provider`, `raw_geometry_points`, `notes`) và 27/41 cột của CSV không được mô tả; từ điển ghi `route_id` mẫu `R01`, `time_slot` kiểu int, CSV dùng `R1` và chuỗi (`dem`, `toi`…). Từ điển quy định `actual_duration_min` "để trống nếu chỉ tra cứu bản đồ", nhưng `actual_travel_time` của `trips_history.csv` điền đủ 3.642/3.642 dòng và bằng `est_time_min` ở 100% dòng (nhãn là ước tính bản đồ). (2) `data_quality_report.md` nêu `prepare_week4_data.py` và đường dẫn `data/simulated/…`, `data/scripts/…`: `git ls-files | grep prepare_week4` rỗng, các file nay nằm ở `gps_data/`. (3) `gps_simulator.py build` và `traffic_summary.py` đọc `gps_data/processed/traffic_observations.csv`, file này không tồn tại (nằm ở `data/traffic_observations.csv`); chỉ kiểm bằng `ls`/đọc mã, không chạy script (script ghi file).
- **Nguyên nhân:** dữ liệu và script được dời giữa `data/` ↔ `gps_data/` mà tài liệu/đường dẫn không cập nhật; từ điển viết trước khi thêm cột TomTom/nhãn (Tuần 3-5).
- **Ảnh hưởng:** không tái lập được 19.645 điểm GPS mô phỏng và `traffic_summary.csv` từ mã trong repo; người đọc theo từ điển sẽ hiểu sai `actual_*` là thời gian đo thật (rủi ro khi trình bày độ chính xác). Dữ liệu hiện có vẫn đọc được và gắn cờ đúng (`is_simulated`, `data_source`).
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ `data/`, `gps_data/`) cập nhật từ điển theo 41 cột thực + định nghĩa `label_type`; sửa đường dẫn trong báo cáo và `ROOT`/`PROCESSED` của script hoặc ghi rõ "chỉ để lưu trữ"; thêm lại hoặc gỡ tham chiếu `prepare_week4_data.py`.
- **Ưu tiên:** trung bình (trước khi nộp báo cáo dữ liệu).
- **Đã xử lý (19/12/2026):** `docs/data-notes.md` §7 ghi lệch từ điển dữ liệu (6 cột thừa, 27/41 cột thiếu, kiểu/mẫu lệch, `actual_*`), đường dẫn `gps_simulator.py build`/`traffic_summary.py` (nằm trong `gps_data/`, không sửa) và báo cáo `data_quality_report.md`, kèm cách chạy tạm. Còn MỞ (cần duyệt chạm `data/`, `gps_data/`): cập nhật `data_dictionary.xlsx`, sửa `PROCESSED`/báo cáo trong `gps_data/`.


## AUD-036 — Gọi OSRM demo công cộng không User-Agent, không giới hạn tốc độ; TTL cache lệch tài liệu
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: DATA_INTEGRATION_REPORT §3.1). Liên quan AUD-019 (hai client OSRM).
- **Vị trí:** `osm/routing/osrm_config.py:15` (mặc định `https://router.project-osrm.org`); `osm/routing/route_service.py:44-48`, `osm/routing/osrm_cache.py:75` (`requests.get` không `headers`, nên User-Agent là mặc định của `requests`); `backend/src/osrm_client.py:185` (`headers={"Accept": "application/json"}`); `osm/routing/osrm_cache.py:11` (docstring "mặc định 600") so với `:33,35` (`"60"`); `backend/app/api/v1/geocode.py:26` (so sánh: Nominatim có `USER_AGENT` riêng).
- **Hiện trạng:** mặc định trỏ máy chủ demo mà chính `osrm_config.py:4-6` ghi "giới hạn lượt gọi và có thể chậm/ngừng"; bản đồng thuận cộng đồng OSM mô tả demo chỉ để trình diễn và cấm dùng nhiều (nguồn web, xem báo cáo §3.1). Không nhánh nào gửi User-Agent định danh ứng dụng hay giới hạn tốc độ phía mình (Nominatim thì có: 1 req/s, `geocode.py:29`). Cache `osrm_get` có TTL 60 s trong mã, tài liệu ghi 600 s: xe đang chạy đổi tọa độ mỗi lần GPS nên cache gần như không trúng; số lượt gọi thật chưa đo.
- **Nguyên nhân:** demo công cộng được dùng như mặc định cho đồ án; chỉ phần geocode được viết theo chính sách.
- **Ảnh hưởng:** khi nhiều GPS/ETA đồng thời, nguy cơ bị giới hạn/chặn (ETA rơi về nhánh đường chim bay, nhãn `osrm_fallback`); tài liệu hứa cache lâu hơn thực tế.
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ) đặt User-Agent chung trong `osm/routing`; sửa docstring hoặc mặc định; ghi vào README mục "demo: chạy OSRM riêng (`osrm/`)".
- **Ưu tiên:** thấp (trước khi demo với nhiều xe).

## AUD-037 — Geocode giữ khóa toàn cục khi gọi mạng; client `fetch` không timeout
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: DATA_INTEGRATION_REPORT §3.2). Cùng họ với AUD-015 (giữ khóa khi gọi dịch vụ ngoài).
- **Vị trí:** `backend/app/api/v1/geocode.py:43-70` (`with _lock:` bao cả tra cache, `time.sleep`, `requests.get(timeout=10)`); `frontend/src/services/api.js:23` (`fetch` không `AbortController`/timeout).
- **Hiện trạng:** đọc mã: kiểm cache nằm sau khi lấy `_lock` (`:43-46`), khóa chỉ nhả khi gọi Nominatim xong; mỗi lượt gọi mới chờ tối thiểu 1 s (`MIN_INTERVAL_S`) và tối đa 10 s timeout. Hai request đồng thời: request trúng cache vẫn chờ request kia. Phía client, mọi lời gọi `/api/v1` và `/ext/api` dùng `fetch` không timeout; backend treo (vd. OSRM 15 s, AUD-015) thì UI quay đến khi trình duyệt tự ngắt. Chưa chạy tải để đo.
- **Nguyên nhân:** khóa đơn giản để tuân thủ 1 req/s; không có lớp timeout dùng chung ở `request()`.
- **Ảnh hưởng:** tìm địa chỉ chậm bất thường khi có nhiều người dùng; UI không báo lỗi khi backend không phản hồi.
- **Đề xuất:** (chờ duyệt) kiểm cache trước khi lấy khóa; thêm timeout 15-30 s trong `request()` kèm thông báo lỗi.
- **Ưu tiên:** thấp.

## AUD-038 — Hợp đồng ngầm: `order_id` mang hai nghĩa giữa các API
- **Mức / Trạng thái:** LOW / MỞ (Phát hiện: Lần #1, 18/12/2026; báo cáo: DATA_INTEGRATION_REPORT §2.1)
- **Vị trí:** `backend/logistics_ext/services/route_optimization/routes_service.py:128` (`"order_id": o["order_code"]` khi tạo chuyến cũ) và `:192-193` (`stops[].order_id` là khóa số, kèm `order_code`); `frontend/src/components/map/fleetView.js:39,42,45` (khớp `stop_etas[].order_id` với `s.order_code`, rồi đặt lại `order_id: s.order_code`); `frontend/src/services/vrpApi.js:9` (`order_ids` là khóa số).
- **Hiện trạng:** cùng tên trường, hai kiểu/nghĩa: trong `/ext/api/routes` và `/orders` `order_id` là INTEGER (`db.py:orders.order_id`), còn trong kho chuyến cũ, `live.stop_etas[].order_id` và `/api/v1/routes/multistop` là chuỗi tự do (= `order_code` với chuyến tạo từ ext). Ánh xạ được kiểm bằng test (`tests_ext/test_ext_flow.py:377,398`; `FleetVehicleMarkers.test.js:188-196`) nhưng `docs/api-contract.md` và `docs/extension.md` không nêu quy ước (grep `order_code` trong `docs/` rỗng).
- **Nguyên nhân:** hệ ETA cũ có trước, dùng `order_id` là chuỗi; phần mở rộng thêm `order_code` để nối.
- **Ảnh hưởng:** dễ nhầm khi thêm tính năng (so khóa số với mã chuỗi cho kết quả rỗng, im lặng — `fleetView.js:42` trả "Chưa có ETA cho điểm này"); chưa thấy lỗi thật.
- **Đề xuất:** (chờ duyệt) ghi quy ước vào `docs/extension.md`; về lâu dài đổi tên trường chuỗi thành `order_code` ở `stop_etas`.
- **Ưu tiên:** thấp.

## AUD-039 — Nhãn ETA toàn là ước tính của bản đồ; số liệu/chữ "dữ liệu thật" lỗi thời
- **Mức / Trạng thái:** MEDIUM / ĐÃ SỬA (74c035f) (Phát hiện: Lần #1, 18/12/2026; báo cáo: DATA_INTEGRATION_REPORT §1.1). Liên quan AUD-034, AUD-035.
- **Vị trí:** `data/trips_history.csv` (cột `actual_travel_time`, `est_time_min`, `label_type`); `eta_model/models/route_eta_model.metrics.json` (`rows_by_source`, `metrics`, `note`); `eta_model/README.md:44-52`; `docs/danh_gia_ml_dl.md:241,252`.
- **Hiện trạng:** pandas đọc `trips_history.csv`: `actual_travel_time == est_time_min` ở 3.642/3.642 dòng, sai khác tối đa 0,0; `label_type` chỉ có `map_api_forecast` 2.016 / `map_api_live` 885 / `map_estimate` 741, không dòng `measured` (`data/measured/` không có dữ liệu). Nên MAE 1,14 phút (time-split, n=326, `metrics.json`) là độ khớp giữa model và ước tính bản đồ, không phải sai số so với thời gian chạy thực. Bảng "Kết quả hiện tại" ở `eta_model/README.md:44-52` lỗi thời: ghi 741 chuyến (train 2026-11-28), leave-route-out R1/R2/R3 = 1,43/2,67/2,9; `metrics.json` (train 2026-12-12) ghi 3.642 dòng và 7,93/3,25/6,58 phút. `docs/danh_gia_ml_dl.md:241,252` viết "trên dữ liệu thật" cho `trips_history.csv` (3642 chuyến TomTom/Google Maps) — nguồn là thời gian của nhà cung cấp bản đồ, chữ "thật" dễ bị đọc là đo thật; ngay `:242` của cùng đoạn đã có chú thích "thời gian là của nhà cung cấp bản đồ, **không phải GPS xe thật**" (nên vấn đề là cách viết, không phải che giấu). Dự án đã công bố bản chất nhãn ở `docs/data-notes.md` §4 (phần nhãn ước tính), `eta_model/README.md:55`, `docs/danh_gia_ml_dl.md:31`, `frontend/src/pages/ModelEvaluationPage.jsx:214-215`; phần chưa có là đồng nhất 100% nhãn = ước tính và số liệu README/chữ "thật" mâu thuẫn các chỗ đó. `docs/data-notes.md` §3 chỉ nói nguồn nhãn chênh nhau, không nêu điều này.
- **Nguyên nhân:** chưa thu được chuyến đo thật; README không cập nhật sau lần huấn luyện 12/12; cách viết "dữ liệu thật" để phân biệt với GPS mô phỏng.
- **Ảnh hưởng:** người đọc README thấy leave-route-out 1,43-2,9 phút (lạc quan, so với 3,25-7,93) và có thể coi MAE 1,14 là độ chính xác thực tế khi trình bày/bảo vệ.
- **Đề xuất:** (chờ duyệt, chạm vùng bảo vệ `eta_model/`, `docs/`) cập nhật bảng README theo `metrics.json`; thay "dữ liệu thật" bằng "nhãn của nhà cung cấp bản đồ"; thu 30-60 chuyến đo thật theo `data/measured/README.md` rồi báo MAE riêng cho nguồn `measured`.
- **Ưu tiên:** trung bình (trước khi trình bày/bảo vệ).
- **Đã xử lý (19/12/2026):** bảng `eta_model/README.md` cập nhật theo `metrics.json` (3.642 dòng; time-split 4,64/1,02/1,14; leave-route-out R1 2,65/6,88/7,93, R2 5,08/3,15/3,25, R3 6,90/4,99/6,58), nêu RF mới chỉ rõ ràng tốt hơn baseline ở R2 (R3 nhỉnh hơn về MAE 6,58 so với 6,90 nhưng kém về tỷ lệ ≤ 10 phút 84,1% so với 89,1%; R1 kém cả hai) và MAE là độ khớp với ước tính bản đồ; `docs/danh_gia_ml_dl.md` §7.1 đổi "dữ liệu thật" thành "nhãn của nhà cung cấp bản đồ"; `docs/data-notes.md` §6 ghi 100% nhãn = ước tính. Còn MỞ: thu 30-60 chuyến đo thật (`data/measured/`).
