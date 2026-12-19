# Luồng dữ liệu — hiện tại và đích (không đổi về bản chất)

> Kiến trúc đích ở đây gần như trùng với hiện trạng — hệ thống đã có luồng dữ liệu rõ ràng, một
> chiều, không vòng lặp. Tài liệu này mô tả lại tường minh để dùng làm tham khảo, không phải một
> thiết kế lại.

> **Trạng thái (cập nhật 19/12/2026, AUD-018):** đã áp dụng tới Phase 4. `services/` nay tách thành 8 gói con
> (`authentication`, `decision_support`, `fleet_management`, `risk_management`, `route_optimization`,
> `shared`, `shipment_management`, `tracking`); tên file phẳng cũ (`orders.py`, `routes.py`, `reopt.py`, `accounts.py`...)
> trong tài liệu này là tên trước Phase 4, nay là `orders_service.py`, `routes_service.py`, `reopt_service.py`,
> `authentication/service.py`... Các vi phạm F-01..F-04 đã được dọn ở Phase 3: ngoài `adapters/legacy_eta.py` và
> `main.py:19` không còn import `app`/`src` từ `logistics_ext/`. Chỗ nào dưới đây ghi "VI PHẠM F-01" là ảnh chụp
> lịch sử trước khi dọn.

## 1. Luồng tạo đơn → giao hàng → cập nhật ETA (luồng chính)

```
Khách hàng (web/customer.js hoặc frontend/ React)
   │ POST /ext/api/orders  (+ Idempotency-Key, chống tạo trùng khi mất mạng/bấm 2 lần)
   v
api/orders.py  →  services/orders.py  (ghi bảng `orders`, `order_details`, trạng thái NEW)
   │
   │ Nhân viên xác nhận: POST /orders/{id}/confirm → services/lifecycle.set_order_status
   v
Nhân viên tạo tuyến: POST /ext/api/routes  (chọn shipper, danh sách order_id, depot)
   │
   v
services/routes.py
   │  optimize=true → gọi adapters.legacy_eta.optimize_sequence()
   │                      → app/api/v1/endpoints.plan_multistop_route (hệ gốc, 2-5 điểm)
   │  LUÔN gọi adapters.legacy_eta.create_trip()
   │                      → app/api/v1/trips.create_trip (tạo "trip" trong trips.db của hệ gốc)
   v
Ghi bảng `routes`, `route_stops` (logistics_ext.db) — route_id mới liên kết với trip_id hệ gốc
   │
   v
Shipper bắt đầu giao, gửi GPS định kỳ (web/shipper.js hoặc thiết bị thật)
   │ POST /ext/api/routes/{id}/gps
   v
services/tracking.py → adapters.legacy_eta.ingest_gps()
   │                      → app/api/v1/endpoints.ingest_gps_telemetry (hệ gốc)
   │                           → eta_model/inference/route_eta_model.py (Random Forest: hệ số kẹt
   │                             xe theo giờ) → ETA mới + nhãn delay_risk (on_time/at_risk/late)
   v
Ghi bảng `gps_locations`, `eta_logs` (logistics_ext.db)
   │
   │ delay_risk != on_time → services/alerts.py mở/cập nhật `delay_alerts`
   │                             → services/notifications.py → core/queue.py (nền) → `notifications`
   v
Nhân viên/khách hàng thấy cảnh báo qua GET /ext/api/alerts, /ext/api/notifications
```

## 2. Luồng tính lại tuyến khi có rủi ro (reopt) — liên domain rõ nhất trong hệ thống

```
GPS mới (như luồng 1) → delay_risk = at_risk/late  HOẶC  shipper báo sự cố (exceptions.py,
                                                           ví dụ VEHICLE_BREAKDOWN)
   │
   v
services/reopt.py
   │  gọi backend/src/delay_risk_detector.assess() + decide_reoptimization()
   │     (thuật toán gốc, quyết định có nên tính lại hay không — khác với nhãn delay_risk hiển thị)
   │  nếu nên tính lại: gọi app/services/multistop_optimizer.replan() (trực tiếp — VI PHẠM F-01,
   │     xem phase-01-architecture-audit.md; trong kiến trúc đích sẽ đi qua adapters/)
   v
Ghi `reopt_suggestions` (status=PENDING, current_sequence, proposed_sequence, improvement_s)
   │
   │ Nhân viên duyệt: POST /ext/api/reopt/{id}/approve
   v
services/reopt.py → adapters.legacy_eta.reorder_trip_stops()  (áp thứ tự mới vào trip["stops"]
                     của HỆ GỐC — vá lỗ hổng đã ghi trong docstring: trước đây duyệt chỉ đổi những
                     gì nhân viên THẤY, không đổi cách GPS tự động đánh dấu điểm kế tiếp)
   │
   v
services/audit.py ghi nhật ký hành động (ai duyệt, lúc nào, tuyến nào)
```

## 3. Luồng what-if simulation (decision_support) — KHÔNG ghi dữ liệu thật trừ khi "apply"

```
Nhân viên: POST /ext/api/routes/{id}/simulate  (vd. thêm/bớt đơn, xem tuyến thay đổi thế nào)
   │
   v
services/simulation.py
   │  gọi app/services/multistop_optimizer.evaluate_order() (trực tiếp — VI PHẠM F-01)
   │  gọi app/services/osrm_client (trực tiếp — VI PHẠM F-01)
   │  TÍNH TOÁN THUẦN, không ghi DB (chế độ xem trước)
   v
Trả kết quả giả lập cho nhân viên xem
   │
   │ Nếu nhân viên đồng ý: POST .../simulate với apply=true (hoặc endpoint apply riêng)
   v
services/simulation.py → thực sự ghi `route_stops`, gọi
   adapters.legacy_eta.append_trip_stop()/reorder_trip_stops() (áp dụng thật vào hệ gốc)
   → services/audit.py ghi nhật ký
```

## 4. Luồng huấn luyện/đánh giá mô hình (offline, không phải request-time)

```
data/, gps_data/ (dữ liệu thô + mô phỏng)
   │
   v
eta_model/training/train_route_eta_model.py → eta_model/models/route_eta_model.joblib
                                                + route_eta_model.metrics.json
   │
   v
eta_model/inference/route_eta_model.py  (dùng trong luồng 1 và 2, request-time)

scripts/eval_delay_warning.py  (phát lại 30 chuyến GPS mô phỏng, 6 kịch bản S01-S06)
   → gọi ĐÚNG hàm tính ETA của hệ thống thật (không mô phỏng lại logic)
   → docs/report/danh_gia_canh_bao_tre.md

scripts/train_risk_model.py --offline  (TUỲ CHỌN, tắt mặc định)
   → logistics_ext/ml/risk_model.py (bật bằng EXT_RISK_MODEL=1)
   → docs/danh_gia_ml_dl.md
```

## 5. Hai CSDL không bao giờ JOIN trực tiếp với nhau

`trips.db` (hệ gốc) và `logistics_ext.db` (mở rộng) là 2 kết nối SQLite độc lập. Liên kết logic
duy nhất giữa chúng là chuỗi `trip_id`/`route_id` lưu ở cả hai phía (`routes.trip_id` trong
`logistics_ext.db` trỏ tới trip trong `trips.db`) — không có foreign key thật giữa 2 file, việc
đồng bộ hoàn toàn dựa vào `adapters/legacy_eta.py` gọi đúng API công khai của hệ gốc mỗi khi cần
đọc/ghi phía bên kia. Đây là ranh giới dữ liệu đúng đắn, nên giữ nguyên trong mọi kịch bản tương
lai — không gộp 2 CSDL, không thêm foreign key chéo file.
