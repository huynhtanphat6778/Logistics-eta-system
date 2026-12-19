# Sửa 39 vấn đề kiểm định lần #1 — kế hoạch thực hiện

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps dùng `- [ ]`.

**Goal:** đóng các vấn đề AUD-001..039 trong `audit/ISSUES.md` theo lộ trình `audit/IMPROVEMENT_ROADMAP.md`, mỗi đợt một PR, merge khi CI xanh + review sạch.

**Architecture:** sửa tại chỗ theo cấu trúc hiện có (FastAPI `backend/app` + `backend/logistics_ext`, React `frontend`, UI tĩnh `backend/logistics_ext/web`). Không thêm thư viện. Test viết trước cho mọi thay đổi hành vi.

**Tech Stack:** Python 3.14/FastAPI/SQLite/pytest; React 19/Vite/vitest; JS thuần cho UI tĩnh.

**Spec:** `audit/ISSUES.md` (chi tiết từng AUD: vị trí, nguyên nhân, đề xuất) + quyết định người dùng 19/12/2026 08:05 (bên dưới).

## Quyết định người dùng (19/12, bắt buộc)
- AUD-006: **bắt đăng nhập** cho mọi route ghi (POST/PUT/PATCH/DELETE) của `/api/v1`; đọc vẫn mở.
- AUD-022: GPS trong 150 m chỉ đánh dấu **"đã tới"**; **"đã giao" chỉ khi shipper bấm xác nhận**.
- Mục lớn làm **bản tối thiểu**: AUD-014 chặn chạy > 1 worker + tài liệu; AUD-024 tối ưu > 5 điểm bằng heuristic không thêm thư viện; AUD-030 trang shipper gửi GPS bằng định vị trình duyệt; AUD-032 đơn thất bại được xếp lại vào tuyến mới.
- Merge từng đợt khi CI xanh + review sạch; cuối cùng báo tổng.
- Từ trước (vẫn hiệu lực): `data/`, `gps_data/` **không sửa** (dữ liệu); không xoá file/CSDL có sẵn; không thêm thư viện.

## Global Constraints
- Python test: `cd backend && python -m pytest -q tests -p no:cacheprovider` và **riêng** `python -m pytest -q tests_ext -p no:cacheprovider`; frontend: `cd frontend && npx vitest run && npx eslint . && npx prettier --check .`. Mọi bộ phải xanh sau mỗi task.
- Kiến trúc: chỉ `backend/logistics_ext/adapters/legacy_eta.py` được import `app`/`src` từ `logistics_ext` (`tests_ext/test_architecture_rules.py`); `app` không import `logistics_ext`.
- Mọi runtime chạy `uvicorn logistics_ext.main:app` (start.ps1, start.sh, Docker) → chốt chặn chung cho `/api/v1` đặt ở `logistics_ext/main.py`.
- Không xoá file có sẵn: code chết thì gỡ khỏi đường chạy và ghi "deprecated", hoặc xoá chỉ khi là code (không phải model/dữ liệu) và không còn ai import — ghi lý do trong commit.
- Mỗi task cập nhật trạng thái AUD tương ứng trong `audit/ISSUES.md` (bảng + mục chi tiết: `ĐÃ SỬA` kèm commit, hoặc `BỎ QUA`/`MỞ` kèm lý do) — đây là sổ theo dõi.
- Văn bản người dùng thấy: tiếng Việt.

## Review Focus
- Bật đăng nhập cho `/api/v1` làm gãy các trang cũ (Theo dõi GPS, So sánh tuyến, Nhiều điểm) và adapter `legacy_eta` → test phải gọi qua HTTP có/không token, và adapter gọi trực tiếp vẫn chạy.
- "Đã tới" thay "đã giao": ETA, `last_completed_stop`, `stop_etas`, cảnh báo, phát lại mô phỏng (`scripts/eval_*`) đang coi đã-tới = xong → điểm đã tới chưa xác nhận vẫn là điểm hiện tại (đang giao), không bị bỏ khỏi ETA.
- Hủy/gán lại tuyến khi đang giao: đơn đã giao giữ nguyên, chỉ điểm PENDING quay lại `CONFIRMED`; shipper về `AVAILABLE`; chuyến cũ dừng nhận GPS.
- Dữ liệu mô phỏng gắn nhãn ở cả API và UI; không còn số bịa khi API lỗi (hiện "chưa có dữ liệu").
- Chặn > 1 worker không được làm hỏng `--reload` khi dev.

---

### Task 1: Đợt 1a — chốt cổng ghi `/api/v1` (AUD-006, AUD-017)
**Files:** `backend/logistics_ext/main.py` (middleware), `frontend/src/services/*.js` gọi `/api/v1` ghi, test `tests_ext/test_v1_write_guard.py`.
- [ ] Test trước: POST `/api/v1/gps/ingest`, POST/DELETE `/api/v1/trips`, POST `/api/v1/trips/{id}/reset`, POST `/api/v1/routes/compare`, POST multistop **không token → 401**; có token hợp lệ (mọi vai trò) → như cũ; GET vẫn mở; adapter `legacy_eta.ingest_gps` vẫn chạy (không qua HTTP).
- [ ] AUD-017: `/api/v1` ghi vào chuyến do `logistics_ext` quản lý (chuyến gắn tuyến ext) → **409** "chuyến do hệ thống điều phối quản lý, dùng /ext/api"; test.
- [ ] Middleware trong `logistics_ext/main.py` dùng chính hàm giải mã token của `logistics_ext` (không sửa `app/`); frontend gửi `Authorization` cho các lời gọi ghi `/api/v1` (dùng token đang lưu như `api.js`).
- [ ] Cập nhật AUD-006, AUD-017 trong ISSUES.md.

### Task 2: Đợt 1b — trung thực số liệu (AUD-026, AUD-029, AUD-039, AUD-035, AUD-018, AUD-005 phần giảm thiểu)
**Files:** API `/traffic/summary` (backend/app), trang giao thông + `HomeDashboardPage.jsx`, `docs/*`, `eta_model/README.md`, `backend/logistics_ext/README.md`, `logistics_ext/main.py` (log khởi động).
- [ ] AUD-026: `/traffic/summary` trả thêm `is_simulated`/`data_source` (tỷ lệ mô phỏng); trang giao thông hiện nhãn "Dữ liệu mô phỏng" rõ ràng; test backend + vitest.
- [ ] AUD-029: bỏ hệ số 1,0/0,96/0,92 và số dự phòng cứng; nếu không lọc thật theo ngày được thì bỏ bộ lọc; API lỗi → "Chưa có dữ liệu"; vitest.
- [ ] AUD-039/035/018: sửa tài liệu (bảng `eta_model/README.md` lấy từ `models/route_eta_model.metrics.json`; "dữ liệu thật" → "ước tính của nhà cung cấp bản đồ"; ghi lệch từ điển dữ liệu vào `docs/data-notes.md` vì `data/` không được sửa; cập nhật tài liệu kiến trúc). Script `gps_simulator build` sai đường dẫn: sửa code script nếu nằm ngoài `data/`/`gps_data/`, nếu không thì ghi chú.
- [ ] AUD-005 (giảm thiểu, vẫn ĐANG ĐIỀU TRA): khởi động in đường dẫn CSDL tài khoản và cảnh báo khi 0 tài khoản kèm hướng dẫn `EXT_ADMIN_*`; sửa đường dẫn CSDL sai trong `backend/logistics_ext/README.md`; test log/cảnh báo.
- [ ] Cập nhật ISSUES.md.

### Task 3: Đợt 2a — lỗi có log, không trả cờ an toàn giả (AUD-010)
- [ ] Test trước: kiểm miền ETA lỗi → trả `None`/"không xác định" (không phải "trong miền"), có log WARNING; OSRM lỗi → log; frontend `.catch(() => {})` thay bằng `console.warn` có ngữ cảnh (vitest nếu có logic).
- [ ] Sửa ở `eta_model/inference/route_eta_model.py`, `osm/routing/*`, `app/` theo vị trí trong AUD-010; giữ các chỗ `None` có chủ ý (110, 126).

### Task 4: Đợt 2b — "đã tới" vs "đã giao" (AUD-022, AUD-001)
**Files:** `app/services/trip_state_service.py`, `app/services/realtime_eta_service.py`, `logistics_ext/services/tracking/service.py`, `logistics_ext/services/route_optimization/routes_service.py`, `logistics_ext/api/routes.py`, `logistics_ext/adapters/legacy_eta.py`, `logistics_ext/web/shipper.js|html`, scripts eval.
- [ ] Test trước: GPS trong 150 m → điểm `ARRIVED` (chuyến cũ) / đơn vẫn `IN_DELIVERY`, không thông báo khách; ETA coi điểm `ARRIVED` là điểm hiện tại (thời gian giao còn lại), không bỏ; POST `/ext/api/routes/{rid}/orders/{oid}/deliver` (shipper của tuyến) → `DELIVERED`, điểm chuyến `COMPLETED` với `completed_at`, thông báo khách; xác nhận điểm chưa tới vẫn được (ghi chú vị trí xa) — chọn: cho phép nhưng lưu khoảng cách tới điểm.
- [ ] AUD-001: điểm thất bại cũng ghi `completed_at` (giờ báo) và được tính quãng đường trong `observed_fallback_speed_kmh`; test.
- [ ] Nút "Đã giao" trên trang shipper tĩnh (`web/shipper.js`).
- [ ] Cập nhật test cũ đang khẳng định tự `DELIVERED` (ghi lý do) và `scripts/eval_*` để phát lại coi giờ tới thật = xác nhận (giữ số đo cũ so sánh được: ghi chú trong docs nếu số đổi).

### Task 5: Đợt 2c — lối thoát điều phối + điều kiện tạo tuyến (AUD-021, AUD-027, AUD-025, AUD-028)
- [ ] Test trước: POST `/ext/api/routes/{rid}/cancel` (staff/admin, lý do) → điểm PENDING về `CONFIRMED`, đơn đã giao giữ nguyên, tuyến `CANCELLED`, shipper `AVAILABLE`, chuyến cũ ngừng nhận GPS (409); khoá shipper đang giao thì tuyến của họ bị hủy theo cách đó (hoặc chặn khoá kèm thông báo — chọn: hủy tuyến tự động + nhật ký).
- [ ] AUD-027: kiểm shipper rảnh + đơn `CONFIRMED` nằm trong cùng giao dịch ghi của `create_route` (dùng probe `audit/probes/test_race.py` làm test hồi quy có assert).
- [ ] AUD-025: xe `MAINTENANCE` hoặc shipper chưa gán xe → 409 khi tạo tuyến; đơn thiếu cân nặng → tính 0 kg và trả cảnh báo trong phản hồi.
- [ ] AUD-028: không mở 2 sự cố cùng loại cho cùng tuyến khi sự cố cũ còn mở; `resolve` trả xe về `ACTIVE` nếu sự cố đã đặt xe `MAINTENANCE`.

### Task 6: Đợt 2d — cảnh báo trễ mọi điểm (AUD-023)
- [ ] Test trước: điểm thứ 3 có `stop_etas[].delay_risk = late` trong khi điểm kế tiếp đúng hạn → có cảnh báo cho điểm 3 (khử trùng theo đơn); một hằng số ngưỡng `at_risk` dùng chung; một định nghĩa "giao xong" (trạng thái khác PENDING).

### Task 7: Đợt 2e — giao diện điều phối (AUD-033)
- [ ] Trong UI nhân viên (React, theo mẫu trang hiện có): danh sách đề xuất tính lại tuyến (duyệt/từ chối), sự cố (mở/giải quyết), nhật ký, lịch sử ETA của tuyến — gọi đúng API sẵn có; vitest cho phần dữ liệu thuần. Giao diện tối giản (UX/UI làm lại sau).

### Task 8: Đợt 3a — GPS thật + giao lại đơn thất bại + khách thấy ETA (AUD-030, AUD-032, AUD-031)
- [ ] AUD-030: trang shipper tĩnh: nút "Bật GPS" dùng `navigator.geolocation.watchPosition`, gửi tối đa 1 lần/5 giây lên `/ext/api/routes/{rid}/gps`, hiện lỗi quyền/không hỗ trợ; ghi rõ cần HTTPS hoặc localhost.
- [ ] AUD-032: staff "Giao lại": đơn `FAILED` → `CONFIRMED` (giữ lịch sử lý do); lý do thất bại chọn từ danh sách chuẩn + ghi chú; test máy trạng thái.
- [ ] AUD-031: API đơn của khách trả ETA/giờ tới dự kiến + rủi ro của điểm (từ `stop_etas`, không tự tính); trang khách hiển thị; test.

### Task 9: Đợt 3b — vòng phản hồi + tối ưu > 5 điểm + cô lập test (AUD-034, AUD-024, AUD-003)
- [ ] AUD-034: endpoint `/ext/api/reports/eta-accuracy` (staff): so ETA dự báo lần đầu/gần nhất (eta-history) với `completed_at` thật, MAE + tỷ lệ cảnh báo đúng; ghi rõ khi chưa có dữ liệu giao thật; `docker-compose.yml` thêm dòng chú thích `EXT_RISK_MODEL`; test.
- [ ] AUD-024: > 5 điểm dùng nearest-neighbor + 2-opt (thuần Python) cho tối ưu và đề xuất tính lại; ghi rõ "heuristic" trong phản hồi; test chất lượng ≥ thứ tự gốc trên ca có lời giải biết trước.
- [ ] AUD-003: tìm trạng thái toàn cục rò giữa `tests` và `tests_ext` (rate limit, env) và cô lập; `pytest tests tests_ext` một tiến trình phải xanh.

### Task 10: Đợt 4 — vận hành (AUD-014, AUD-015, AUD-016, AUD-019, AUD-036, AUD-037, AUD-038)
- [ ] AUD-014: khởi động từ chối khi `WEB_CONCURRENCY`/`--workers` > 1 (thông báo rõ), không ảnh hưởng `--reload`; tài liệu vận hành.
- [ ] AUD-015: gọi OSRM ngoài khoá DB toàn cục (tính trước, ghi sau, kiểm lại trạng thái khi ghi); test không giữ khoá khi OSRM chậm.
- [ ] AUD-016: `/monitor` lấy dữ liệu theo lô (không N+1), bỏ deepcopy thừa, giữ hợp đồng; test số truy vấn hoặc thời gian trên 50 tuyến.
- [ ] AUD-019/036: một chính sách OSRM chung (timeout, thử lại, cache TTL đúng tài liệu), User-Agent, giới hạn tốc độ tới máy chủ demo.
- [ ] AUD-037: geocode chỉ khoá phần cache; frontend `fetch` có timeout (AbortController).
- [ ] AUD-038: tài liệu hợp đồng `order_id`/`order_code` trong `docs/extension.md`.

### Task 11: Đợt 5 — dọn nợ (AUD-007, 008, 009, 011, 013, 020, 012, 004)
- [ ] AUD-007/008: một `route_selector` (giữ bản đang chạy), một hàm haversine dùng chung trong mỗi phía (app, logistics_ext — không import chéo), bán kính thống nhất; test giữ xanh.
- [ ] AUD-009: gộp tiện ích trùng frontend (`escapeHtml`, Douglas–Peucker) vào một module; backend `_row_or_404` một chỗ.
- [ ] AUD-011: gỡ code chết khỏi đường chạy theo Global Constraints (không xoá model/dữ liệu).
- [ ] AUD-013: CORS từ biến môi trường; health không lộ chuỗi lỗi; tài khoản demo trong bundle chỉ khi bật demo.
- [ ] AUD-020: test kiến trúc quét toàn `logistics_ext` (trừ adapters); bỏ tác dụng phụ khi import `main.py` nếu được mà không đổi hành vi.
- [ ] AUD-012: **BỎ QUA có lý do** — các trang dài sẽ được viết lại trong đợt UX/UI ngay sau; ghi vào ISSUES.md.
- [ ] AUD-004: **BỎ QUA** — `data/`/`gps_data/` không được sửa; ghi chú khi trình bày.

### Task 12: Kiểm định lại + báo cáo
- [ ] Chạy lại `audit/probes`, đổi probe thành assert cho vấn đề đã sửa; cập nhật `AI_AUDIT_REPORT.md` (lần #2 nhật ký), `IMPROVEMENT_ROADMAP.md`; AUD-002/005 giữ trạng thái chờ người dùng.
