# Kiến trúc đích (TƯƠNG LAI — không triển khai trong nhiệm vụ này)

> **Trạng thái (cập nhật 19/12/2026, AUD-018):** đã áp dụng tới Phase 4. `services/` nay tách thành 8 gói con
> (`authentication`, `decision_support`, `fleet_management`, `risk_management`, `route_optimization`,
> `shared`, `shipment_management`, `tracking`); tên file phẳng cũ (`orders.py`, `routes.py`, `reopt.py`, `accounts.py`...)
> trong tài liệu này là tên trước Phase 4, nay là `orders_service.py`, `routes_service.py`, `reopt_service.py`,
> `authentication/service.py`... Các vi phạm F-01..F-04 đã được dọn ở Phase 3: ngoài `adapters/legacy_eta.py` và
> `main.py:19` không còn import `app`/`src` từ `logistics_ext/`. Chỗ nào dưới đây ghi "VI PHẠM F-01" là ảnh chụp
> lịch sử trước khi dọn.


> Tài liệu này mô tả một kiến trúc **khả dĩ, dài hạn**, KHÔNG phải việc cần làm ngay. Khuyến nghị
> thật sự (có nên làm hay không, làm tới đâu) nằm ở `docs/migration/migration-plan.md` — đọc file
> đó trước khi quyết định bất kỳ việc gì từ tài liệu này.

## Vì sao viết tài liệu này dù có thể không làm

Nhiệm vụ yêu cầu thiết kế một kiến trúc đích theo ranh giới domain (fleet, shipment, transportation,
route optimization, ETA, tracking, risk, decision support, authentication) để nhóm có một bức
tranh tham khảo khi hệ thống lớn lên, và để đánh giá một cách trung thực xem việc tổ chức lại có
đáng công sức ở quy mô hiện tại hay không. Nó không phải một bản thiết kế "nên làm ngay".

## 1. Nguyên tắc giữ nguyên từ kiến trúc hiện tại

Những nguyên tắc dưới đây của `docs/cau-truc-du-an.md` vẫn đúng và nên tiếp tục trong mọi kịch bản
tương lai, kể cả nếu không tổ chức lại gì cả:

1. `app/`, `src/`, `eta_model/`, `data/`, `gps_data/`, `frontend/` là vùng bảo vệ — chỉ sửa khi có
   phê duyệt rõ ràng, từng thay đổi một.
2. `logistics_ext` chỉ được gọi vào vùng bảo vệ qua một điểm cầu nối duy nhất (hiện là
   `adapters/legacy_eta.py`) — xem F-01 trong Phase 1 để biết 3 chỗ cần sửa để tuân thủ đúng.
3. Một chiều phụ thuộc: `api → services → core/adapters → (app/ + src/)`. Không có chiều ngược.
4. Tiếng Việt cho thông báo người dùng và chú thích nghiệp vụ, tên hàm/biến snake_case tiếng Anh —
   giữ nguyên quy ước đã có, không đổi ngôn ngữ làm việc của dự án.

## 2. Ranh giới domain (map khái niệm — không phải cấu trúc thư mục bắt buộc)

| Domain | Trách nhiệm | Ánh xạ tới code hiện tại |
|---|---|---|
| `authentication` | đăng ký/đăng nhập, token, vai trò | `core/security.py`, phần đăng nhập/đăng ký trong `services/accounts.py`, `api/auth.py` |
| `fleet_management` | quản lý xe, hồ sơ shipper, khu vực cấm theo loại xe | `services/vehicles.py`, phần hồ sơ shipper trong `services/accounts.py`, `services/zones.py` |
| `shipment_management` | vòng đời đơn hàng | `services/orders.py`, `services/lifecycle.py` |
| `transportation` / `route_optimization` / `multi_stop` | tạo tuyến, tối ưu thứ tự, tính lại khi có sự cố, VRP đa xe | `services/routes.py`, `services/reopt.py`, `services/vrp.py` |
| `eta_prediction` | gọi hệ ETA gốc | phần ETA trong `adapters/legacy_eta.py` (không có service riêng — xem mục 4) |
| `tracking` | nhận GPS thời gian thực, trạng thái chuyến | `services/tracking.py`, phần GPS trong `adapters/legacy_eta.py` |
| `risk_management` | cảnh báo trễ, báo/xử lý sự cố | `services/alerts.py`, `services/exceptions.py` |
| `decision_support` | mô phỏng what-if, nhật ký hành động | `services/simulation.py`, `services/audit.py` |

Domain `transportation`, `route_optimization`, `multi_stop` được gộp một hàng vì trong code thực
tế không có ranh giới rõ giữa 3 khái niệm này — `services/routes.py` vừa tạo tuyến vừa gọi tối ưu 1
xe, `services/reopt.py` xử lý tính lại tuyến (thuộc cả route_optimization lẫn risk response),
`services/vrp.py` là lớp phân nhóm đa xe phía trên `routes.py`. Ép 3 khái niệm vào 3 thư mục riêng
sẽ phải cắt ngang các hàm đang gọi lẫn nhau rất tự nhiên — xem phân tích chi tiết và khuyến nghị ở
`docs/architecture/backend-architecture.md` và `docs/migration/migration-plan.md`.

## 3. Nguyên tắc sở hữu dữ liệu (DB ownership)

Giữ nguyên 2 CSDL SQLite tách biệt như hiện tại — đây đã là một ranh giới domain rõ ràng và đúng
đắn, không cần gộp:
- `backend/app` sở hữu `trips.db` (trạng thái chuyến đi thời gian thực của hệ gốc).
- `logistics_ext` sở hữu `logistics_ext.db` (19 bảng nghiệp vụ mở rộng, theo `core/db.py`).

Không domain nào trong `logistics_ext` nên có CSDL SQLite riêng của chính nó — ở quy mô hiện tại
(1 tiến trình, 1 CSDL, giao dịch nằm trong cùng kết nối), việc tách CSDL theo domain chỉ hợp lý khi
có nhu cầu triển khai nhiều service độc lập, hiện chưa có nhu cầu đó.

## 4. API, dependency direction, thành phần dùng chung

- Mọi router mới vẫn theo mẫu: nhận request → kiểm vai trò (`require(*ROLES)`) → gọi đúng 1 hàm
  service → trả kết quả (hoặc qua `guard()` để đổi `ExtError` thành `HTTPException`).
- Domain `eta_prediction` KHÔNG cần một `services/eta_prediction.py` riêng trong kiến trúc đích:
  nó đã đúng vị trí trong `adapters/` vì toàn bộ domain này chỉ là "gọi hệ gốc", không có nghiệp vụ
  mới nào cần một tầng service riêng — tạo thêm một tầng ở đây sẽ là gián tiếp không cần thiết.
- Thành phần dùng chung giữ ở `core/`: `db.py` (kết nối + giao dịch), `errors.py` (`ExtError`),
  `security.py`, `ratelimit.py`, `queue.py`, `config.py`. Không domain nào nên tự có bản sao của
  các thành phần này.
- Worker nền duy nhất là `core/queue.py` (hàng đợi thông báo). Kiến trúc đích không cần thêm worker
  thứ hai trừ khi có một nhu cầu nghiệp vụ mới cụ thể xuất hiện (không bịa thêm theo đúng tinh thần
  "Rule 16" mà chính dự án đã tự đặt ra, thấy trong chú thích `core/db.py` dòng 226-236 về role
  "manager"/"driver").

## 5. Chiến lược test cho kiến trúc đích

Giữ nguyên phong cách test tích hợp qua HTTP client (`tests_ext/`) làm tầng test chính — đã chứng
minh hiệu quả (93% coverage, 92 test, phát hiện được cả lỗi tích hợp thật giữa các service). Nếu
tổ chức lại theo domain (có làm hay không, xem migration-plan.md), nguyên tắc giữ nguyên: mỗi domain
mới nếu có vẫn nên có ít nhất 1 file test tích hợp tương ứng, đặt tên theo domain, không bắt buộc
test đơn vị cho từng hàm nội bộ trừ khi logic đó có nhánh phức tạp (ví dụ thuật toán sweep trong
`vrp.py`, thuật toán tính `_bearing_deg` xứng đáng có test riêng — đã có).

## 6. Data flow tổng quan

Xem sơ đồ chi tiết ở `docs/architecture/data-flow.md`.
