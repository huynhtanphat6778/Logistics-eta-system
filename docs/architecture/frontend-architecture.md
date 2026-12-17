# Kiến trúc frontend đích

> Thiết kế tương lai, không triển khai trong nhiệm vụ này. Khuyến nghị nằm ở
> `docs/migration/migration-plan.md`.

## 1. `frontend/` gốc (React + Vite, JS/JSX — KHÔNG chuyển TypeScript, ràng buộc cứng)

### Hiện trạng (đã đọc code, không suy đoán)

Cấu trúc hiện tại: `pages/` (11 trang) → `services/` (15 file, 1 file/nhóm API) → backend;
`components/` chia `map/` (bản đồ MapLibre), `ui/` (10 file kiểu shadcn/radix, dùng chung mọi
trang), và vài component top-level dùng chung; `store/` (Redux: `authSlice`, `uiSlice`); test đặt
cạnh code (`pages/__tests__/`, `store/__tests__/`) theo đúng quy ước Vitest/Testing Library phổ
biến, không cần đổi.

Đây **đã là một kiến trúc "feature-light, page-based" hợp lý cho quy mô 11 trang** — không phải
một cấu trúc tuỳ tiện cần sửa gấp.

### Kiến trúc đích (nếu lớn hơn nữa trong tương lai)

Giữ nguyên page-based, KHÔNG chuyển sang "feature folders" (`features/orders/`,
`features/routes/`...) trừ khi số trang vượt quá khoảng 20-25 hoặc bắt đầu thấy cùng một cụm
page+service+component lặp lại rõ ràng theo một domain — hiện tại (11 trang, 15 service file, tỷ
lệ gần 1:1 trang/service) **chưa tới ngưỡng đó**.

Ranh giới domain tương ứng phía frontend (chỉ để tham khảo khi cần định vị code, không phải cấu
trúc thư mục bắt buộc):

| Domain (khớp backend) | Trang tương ứng | Service tương ứng |
|---|---|---|
| `route_optimization`/`transportation` | `RouteComparePage`, `MultiStopPage`, `MultiVehicleRoutingPage` | `routesApi.js`, `multiStopApi.js`, `vrpApi.js` |
| `tracking` | `LiveTrackingPage` | `trackingApi.js` |
| `fleet_management` | `VehicleManagementPage`, `ShipperManagementPage`, `ShipperApprovalPage` | `vehiclesApi.js`, `shipperManagementApi.js`, `shipperApprovalApi.js` |
| `risk_management` | (hiển thị trong `LiveTrackingPage`/`HomeDashboardPage`, không có trang riêng) | `notificationsApi.js` |
| `eta_prediction` | `ModelEvaluationPage` | `modelApi.js` |
| `authentication` | `AuthPage` | `authService.js`, `store/authSlice.js` |
| cross-cutting | `HomeDashboardPage`, `TrafficDashboard` | `trafficApi.js`, `geocodeApi.js`, `api.js` (client dùng chung) |

Một trang/API không map gọn 1-1 vào domain duy nhất (ví dụ `RestrictedZonesPage` ↔ `zonesApi.js`
thuộc `fleet_management` theo nghiệp vụ, nhưng về mặt UI lại gần với "cấu hình vận hành" hơn — ranh
giới mềm, không cần ép cứng).

### Khuyến nghị cụ thể cho `frontend/`

Không tổ chức lại cấu trúc thư mục. Việc đáng làm nhất (và rẻ nhất) ở tầng frontend là dọn 9 cảnh
báo ESLint hiện có (`react-hooks/set-state-in-effect`, toàn bộ cùng 1 loại, ví dụ
`src/pages/TrafficDashboard.jsx:61`) — đây là sửa code, KHÔNG phải tái cấu trúc, và theo ràng buộc
của nhiệm vụ này (chỉ đọc) không được thực hiện ở đây; ghi nhận làm input cho Phase 3 nếu được phê
duyệt.

## 2. `logistics_ext/web/` (giao diện /ext, vanilla JS, không build step)

### Đánh giá thẳng thắn: ép vào cấu trúc "modules/components/hooks/stores" kiểu React là KHÔNG phù hợp

Đây là nhận định rõ ràng nhất cần nêu trong tài liệu này. `logistics_ext/web/` hiện tại:
- 650 dòng tổng cộng trên 9 file (4 HTML + 4 JS trang + `common.js` + CSS).
- Vừa mới được tách theo vai trò (`staff.html`/`staff.js`, `shipper.html`/`shipper.js`,
  `customer.html`/`customer.js`, dùng chung `index.html`/`login.js` cho đăng nhập) trong PR gần
  nhất (`4f919ff`) — đây CHÍNH LÀ ranh giới tổ chức đúng cho quy mô này: theo vai trò người dùng,
  không theo domain nghiệp vụ, không theo "component".
- Không có build step, không bundler, không framework — là lựa chọn có chủ đích (giữ nhẹ, dễ chạy,
  không cần `npm run dev` thứ hai) đã ghi trong `docs/cau-truc-du-an.md` ("web/ giao diện /ext:
  html, js, css").

Áp một cấu trúc `modules/`, `components/`, `hooks/`, `stores/` kiểu React lên 650 dòng vanilla JS
này sẽ:
1. Đòi hỏi hoặc giả lập một hệ thống component (tăng độ phức tạp đáng kể so với lợi ích), hoặc
2. Chỉ đổi tên thư mục mà không đổi bản chất (650 dòng DOM string-template vẫn là 650 dòng DOM
   string-template dù nằm trong thư mục tên `components/`).

**Kết luận: KHÔNG tổ chức lại `web/` theo mẫu React.** Ranh giới theo vai trò hiện tại
(staff/shipper/customer + common.js dùng chung) đã là ranh giới đúng và đủ. Nếu `web/` lớn lên
đáng kể trong tương lai (ví dụ vượt 2000-3000 dòng, hoặc staff.js bắt đầu lặp lại nhiều đoạn DOM
string phức tạp), lựa chọn hợp lý tiếp theo là tách `common.js` thành vài file nhỏ hơn theo chức
năng (ví dụ `common-render.js`, `common-api.js`), KHÔNG phải nhảy thẳng lên kiến trúc có build
step.

### Nếu một ngày thực sự cần thêm tương tác phức tạp (không phải bây giờ)

Nếu `web/` cần thêm tương tác phức tạp thật sự (ví dụ bản đồ, form nhiều bước có validate phức
tạp), lựa chọn đúng không phải là "thêm cấu trúc module cho vanilla JS" mà là **cân nhắc có nên
gộp luôn vào `frontend/` React gốc như một route được bảo vệ theo vai trò** (frontend đã có
`store/authSlice.js` xử lý auth) — nhưng đây là một quyết định sản phẩm lớn (bỏ hẳn `/ext`, thay
đổi cách vận hành 1-local hiện tại), ngoài phạm vi và không được khuyến nghị trừ khi có nhu cầu cụ
thể xuất hiện.
