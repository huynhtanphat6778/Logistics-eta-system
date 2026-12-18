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
