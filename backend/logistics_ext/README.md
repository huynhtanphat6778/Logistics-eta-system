# Phần mở rộng: quản lý giao hàng nhiều điểm (tài khoản, đơn hàng, shipper, tuyến, cảnh báo, thông báo)

Gói này **chạy cạnh** hệ thống ETA có sẵn và **không sửa** `app/`, `src/`, `eta_model/`, `data/`, `gps_data/` hay `frontend/`.
Nó chỉ gọi các hàm công khai của hệ thống cũ (tạo chuyến, nhận GPS + tính ETA bằng ML, tối ưu tuyến)
và lưu dữ liệu nghiệp vụ vào SQLite riêng (`EXT_DB_PATH`, mặc định `backend/logistics_ext/core/data/logistics_ext.db`, tính từ `core/db.py`; file bị gitignore. Khi khởi động, log in đường dẫn tuyệt đối và số tài khoản; nếu 0 tài khoản sẽ có cảnh báo kèm cách đặt `EXT_ADMIN_USER`/`EXT_ADMIN_PASSWORD`).

## Chạy
```bash
cd backend
pip install -r requirements.txt
# Tài khoản admin đầu tiên (không có mật khẩu mặc định)
export EXT_ADMIN_USER=admin EXT_ADMIN_PASSWORD='đặt-mật-khẩu-của-bạn'   # PowerShell: $env:EXT_ADMIN_USER="admin"
export EXT_SECRET='chuỗi-bí-mật-dài'        # khóa ký token; bỏ trống = sinh ngẫu nhiên mỗi lần chạy
uvicorn logistics_ext.main:app --port 8000
```
> **Lưu ý vận hành (audit 12/2026, F-05)**: không đặt mặc định cố định cho `EXT_SECRET` là **đúng**
> về bảo mật (tránh lỗi hardcode secret phổ biến) — nhưng nếu bỏ trống, mỗi lần tiến trình khởi
> động lại (restart) sẽ sinh khóa ngẫu nhiên mới, làm **mọi token cũ mất hiệu lực ngay lập tức**
> (toàn bộ người dùng bị đăng xuất). Không ảnh hưởng khi chạy test/CI (mỗi lần chạy test là 1 tiến
> trình mới). Nếu triển khai demo/production chạy dài ngày, **đặt `EXT_SECRET` cố định** trong môi
> trường (`.env`) để không bị đăng xuất hàng loạt mỗi khi restart.
- Giao diện: http://127.0.0.1:8000/ext/ — API: http://127.0.0.1:8000/docs (nhóm "Mở rộng").
- Hệ thống cũ vẫn chạy bình thường ở `/api/v1/...`; chạy `uvicorn app.main:app` như trước nếu không cần phần mở rộng.

## Cấu trúc mã (phân tầng)
```
logistics_ext/
  core/       config, errors, db (13 bảng), security      <- không phụ thuộc tầng khác
  adapters/   legacy_eta.py                               <- DUY NHẤT nơi import từ app/ (hệ thống ETA cũ)
  services/   nghiệp vụ, tách theo domain (audit 12/2026, Phase 4):
                shared/              lifecycle, notifications, idempotency (dùng chung liên domain)
                authentication/      service.py            (đăng ký/đăng nhập/token/khách hàng)
                fleet_management/    vehicles_service, zones_service, shipper_profile_service
                shipment_management/ orders_service
                route_optimization/ routes_service, reopt_service, vrp_service
                tracking/            service.py
                risk_management/    alerts_service, exceptions_service
                decision_support/   simulation_service, audit_service
  schemas/    Pydantic request/response
  api/        router FastAPI, mỏng: kiểm quyền + gọi services
  web/        index.html + login.js (đăng nhập) và staff/shipper/customer.html + .js riêng theo vai trò, common.js dùng chung
  main.py     app = app cũ + router /ext/api + giao diện /ext
```
Quy tắc phụ thuộc: `api -> services -> (core, adapters)`; `adapters` mới được gọi `app/`. Đổi tên/chữ ký hàm của hệ thống cũ chỉ cần sửa `adapters/legacy_eta.py`.

## Chức năng
| Phân hệ | Nội dung |
|---|---|
| Tài khoản | Khách tự đăng ký; admin tạo nhân viên/shipper/admin. Token ký HMAC-SHA256, mật khẩu PBKDF2. Phân quyền theo vai trò. |
| Khách hàng | Hồ sơ và địa chỉ mặc định (có tọa độ). |
| Đơn hàng | Tạo, sửa, xác nhận, hủy. Vòng đời: Mới tạo → Đã xác nhận → Đã phân công → Đang giao → Giao thành công / Giao thất bại / Đã hủy. Mọi chuyển trạng thái được kiểm tra và ghi vào `delivery_progress`. |
| Shipper và tuyến | Nhân viên chọn shipper rảnh + nhiều đơn đã xác nhận → tạo tuyến nhiều điểm (tối ưu thứ tự bằng bộ tối ưu cũ khi ≤ 5 điểm). Một chuyến tương ứng được tạo trong hệ thống ETA cũ. |
| Giao hàng | Shipper bắt đầu, gửi GPS (hệ thống ETA cũ kiểm tra, ghi nhận điểm đã giao và tính ETA bằng ML), báo giao thất bại. |
| Cảnh báo trễ | Mỗi lần có GPS: ghi `eta_logs`; nếu điểm kế tiếp `at_risk`/`late` thì mở `delay_alerts` (không gửi lặp khi cùng mức; tự đóng khi hết nguy cơ hoặc đã giao). |
| Thông báo | Xác nhận đơn → khách; phân công → shipper; cập nhật trạng thái → khách; cảnh báo trễ → nhân viên/admin; giao thất bại → nhân viên/admin và khách. |

## 13 bảng
roles, users, customers, shippers, orders, order_details, routes, route_stops, delivery_progress, gps_locations, eta_logs, delay_alerts, notifications (khóa ngoại bật, ràng buộc CHECK cho trạng thái và tọa độ).

## Kiểm thử
```bash
cd backend
# phần mở rộng (OSRM giả lập tắt: hệ thống dùng ETA dự phòng)
OSRM_BASE_URL=http://127.0.0.1:9 python -m pytest tests_ext -q -c pytest_ext.ini --cov=logistics_ext
# bộ test gốc (không đổi)
OSRM_BASE_URL=http://127.0.0.1:9 TRIP_DB_PATH=:memory: python -m pytest -q
```
Windows PowerShell: dùng `$env:OSRM_BASE_URL="http://127.0.0.1:9"` rồi chạy `python -m pytest tests_ext -q -c pytest_ext.ini`.

## Hạn chế đã biết
- Cảnh báo trễ chỉ xét **điểm giao kế tiếp** (cách hệ thống ETA cũ tính rủi ro), không dự báo cho các điểm sau.
- Giao thất bại đánh dấu điểm trong chuyến cũ bằng `trip_state_service.save` (hàm công khai); ETA tính lại ở ping GPS kế tiếp.
- Giao diện `/ext` là HTML/CSS/JS thuần (thư mục `web/`, không dùng React) để không sửa frontend cũ; sơ đồ tuyến vẽ bằng SVG, không dùng bản đồ nền.
- Thời gian trong giao diện hiển thị theo múi giờ Việt Nam; trong API và CSDL là UTC (ISO 8601).
