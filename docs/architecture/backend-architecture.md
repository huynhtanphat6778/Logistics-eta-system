# Kiến trúc backend đích — `logistics_ext`

> Thiết kế tương lai, không triển khai trong nhiệm vụ này. Khuyến nghị có nên làm hay không nằm ở
> `docs/migration/migration-plan.md`.

> **Trạng thái (cập nhật 19/12/2026, AUD-018):** đã áp dụng tới Phase 4. `services/` nay tách thành 8 gói con
> (`authentication`, `decision_support`, `fleet_management`, `risk_management`, `route_optimization`,
> `shared`, `shipment_management`, `tracking`); tên file phẳng cũ (`orders.py`, `routes.py`, `reopt.py`, `accounts.py`...)
> trong tài liệu này là tên trước Phase 4, nay là `orders_service.py`, `routes_service.py`, `reopt_service.py`,
> `authentication/service.py`... Các vi phạm F-01..F-04 đã được dọn ở Phase 3: ngoài `adapters/legacy_eta.py` và
> `main.py:19` không còn import `app`/`src` từ `logistics_ext/`. Chỗ nào dưới đây ghi "VI PHẠM F-01" là ảnh chụp
> lịch sử trước khi dọn.

## 1. Ánh xạ file phẳng hiện tại → domain đích (nếu tổ chức lại)

Đây là một trong những yêu cầu cụ thể của nhiệm vụ: ánh xạ 15 file `services/*.py` hiện tại (flat)
vào các gói domain. Dưới đây là ánh xạ trung thực — bao gồm cả những chỗ ánh xạ KHÔNG gọn, để
tránh vẽ ra một bức tranh đẹp hơn thực tế.

| File hiện tại (dòng) | Domain đích chính | Domain phụ (nếu tách sẽ phải chia đôi file) |
|---|---|---|
| `accounts.py` (162) | `authentication` (đăng ký/đăng nhập/token) | `fleet_management` (hồ sơ shipper: duyệt, khoá, workload) — **file này thực sự phục vụ 2 domain**, xem mục 2 |
| `vehicles.py` (97) | `fleet_management` | — |
| `zones.py` (105) | `fleet_management` (khu vực cấm theo loại xe) | — |
| `orders.py` (154) | `shipment_management` | — |
| `lifecycle.py` (35) | `shipment_management` (máy trạng thái đơn hàng, dùng chung bởi orders.py VÀ routes.py/simulation.py) | dùng chung thật sự liên domain — xem mục 2 |
| `routes.py` (297, file lớn nhất) | `transportation` / `route_optimization` | gọi cả `multi_stop` (qua bộ tối ưu) lẫn `fleet_management` (gán shipper) |
| `reopt.py` (208) | `route_optimization` | cũng là `risk_management` (quyết định tính lại dựa trên đánh giá rủi ro trễ) |
| `vrp.py` (98) | `multi_stop` | gọi lại `routes.py` cho từng nhóm — phụ thuộc trong-domain rõ ràng |
| `tracking.py` (89) | `tracking` | — |
| `alerts.py` (44) | `risk_management` | — |
| `exceptions.py` (121) | `risk_management` | cũng kích hoạt `route_optimization` (sự cố xe hỏng → trigger reopt) |
| `simulation.py` (284) | `decision_support` | gọi cả `route_optimization` (dùng lại bộ tối ưu) lẫn `shipment_management` (lifecycle) |
| `audit.py` (44) | `decision_support` (nhật ký hành động) | thực chất là hạ tầng cross-cutting, không phải nghiệp vụ domain |
| `notifications.py` (74) | cross-cutting (dùng bởi `risk_management`, `shipment_management`, `fleet_management`) | không thuộc domain nào riêng |
| `idempotency.py` (33) | cross-cutting (hạ tầng, gần `core/` hơn là `services/`) | — |

**Nhận xét trung thực**: 6/15 file (`accounts`, `lifecycle`, `routes`, `reopt`, `exceptions`,
`simulation`) phục vụ nhiều hơn 1 domain một cách tự nhiên, không phải do thiết kế cẩu thả mà vì
nghiệp vụ logistics thật sự liên kết chặt các domain này (một sự cố xe hỏng → phải tính lại tuyến
→ phải đánh giá lại rủi ro trễ, trong cùng một giao dịch nghiệp vụ). Tách cứng theo domain sẽ tạo
ra nhiều lời gọi chéo package hơn là giảm đi — đây là lý do chính khiến khuyến nghị cuối cùng (xem
migration-plan.md) nghiêng về **không tách**.

## 2. Hai trường hợp đáng chú ý nhất khi cân nhắc tách

**`accounts.py` phục vụ 2 domain**: phần `register`/`login`/token thuộc `authentication`; phần
`update_shipper_profile`, `set_shipper_locked`, `shipper_workload`, `approve_shipper`,
`reject_shipper`, `list_pending_shippers` thuộc `fleet_management`. Tách được, nhưng 2 nửa đều nhỏ
(không nửa nào quá 100 dòng) — chi phí tách (sửa import ở mọi nơi gọi, viết lại test cho đúng
module mới) có thể lớn hơn lợi ích ở quy mô hiện tại.

**`lifecycle.py` là máy trạng thái dùng chung**: chỉ 35 dòng (`set_order_status`,
`TRANSITIONS`) nhưng được gọi từ `orders.py` (shipment_management), `routes.py`
(transportation, khi gán đơn vào tuyến), và `simulation.py` (decision_support, khi áp dụng
what-if). Đây đúng nghĩa là một thành phần dùng chung giữa các domain — trong kiến trúc đích nên ở
lại dạng module dùng chung nhỏ, KHÔNG nên bị kéo vào riêng domain `shipment_management` rồi buộc
`routes.py`/`simulation.py` phải import chéo domain.

## 3. Cấu trúc thư mục minh hoạ NẾU chọn tách (một trong các phương án, không phải khuyến nghị)

```
logistics_ext/
├─ domains/
│  ├─ authentication/      service.py (phần auth của accounts.py cũ), router.py
│  ├─ fleet_management/    vehicles_service.py, zones_service.py, shipper_profile_service.py, router.py
│  ├─ shipment_management/ orders_service.py, lifecycle.py (hoặc giữ ở shared/), router.py
│  ├─ route_optimization/  routes_service.py, reopt_service.py, vrp_service.py, router.py
│  ├─ tracking/            service.py, router.py
│  ├─ risk_management/     alerts_service.py, exceptions_service.py, router.py
│  └─ decision_support/     simulation_service.py, audit_service.py, router.py
├─ shared/                 lifecycle.py, notifications.py, idempotency.py
├─ core/                   (giữ nguyên)
├─ adapters/               (giữ nguyên, mở rộng theo F-01)
└─ web/                    (giữ nguyên)
```

**Vì sao đây chỉ là minh hoạ, không phải khuyến nghị**: với quy mô 3116 dòng service hiện tại, cấu
trúc `domains/*/...` này tạo ra step quá nhiều (import chéo `shared.lifecycle`,
`route_optimization.routes_service` từ `decision_support.simulation_service`...) so với lợi ích —
xem phân tích chi phí/lợi ích đầy đủ ở `migration-plan.md`.

## 4. Những gì ĐÃ đúng và nên giữ nguyên dù có tách hay không

- Tầng `api/` mỏng, `services/` chứa nghiệp vụ + SQL, `core/` không phụ thuộc tầng khác — 3 quy
  tắc này đã được tuân thủ tốt (xem Phase 1, chỉ 3/15 file service vi phạm 1 quy tắc phụ ở F-01).
- `ExtError` + `guard()` làm lớp chuyển đổi lỗi nghiệp vụ → HTTP nhất quán trên toàn bộ API.
- 2 CSDL SQLite tách biệt theo đúng ranh giới hệ gốc/hệ mở rộng.
- Test tích hợp qua HTTP client làm tầng kiểm thử chính.

## 5. Một thay đổi NÊN làm độc lập với việc tách domain (độ ưu tiên cao hơn tách domain)

Dọn 3 vi phạm F-01 (adapter) trước khi nghĩ tới việc tách domain lớn hơn — lý do: nếu tách domain
trước khi dọn F-01, 3 import vi phạm đó sẽ bị nhân bản sang 3 package domain khác nhau
(`route_optimization`, `decision_support`, `fleet_management`), làm việc dọn sau này tốn công hơn.
Thứ tự đúng (nếu làm cả hai): F-01 trước, cân nhắc tách domain sau, không bao giờ ngược lại.
