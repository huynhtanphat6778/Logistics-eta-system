# Tiến độ di trú kiến trúc (`logistics_ext`)

Trạng thái dùng: NOT STARTED / IN PROGRESS / BLOCKED / WAITING FOR APPROVAL / COMPLETED.

| Phase | Nội dung | Trạng thái | Ghi chú |
|---|---|---|---|
| Phase 0 | Baseline toàn bộ repo (công nghệ, cấu trúc, trùng lặp, phụ thuộc, test) | **COMPLETED** | `phase-00-baseline.md`, `current-directory-map.md`, `current-dependency-map.md` |
| Phase 1 | Audit kiến trúc (9 phát hiện, F-01 → F-08 + F-09 quy tắc phê duyệt) | **COMPLETED** | `phase-01-architecture-audit.md` — không có phát hiện Critical/High |
| Phase 2 | Thiết kế kiến trúc đích (backend, frontend, dependency, data flow, kế hoạch di trú) | **COMPLETED** | `docs/architecture/*.md`, `migration-plan.md` |
| Phase 3 | Dọn vi phạm adapter (F-01/F-02/F-03) + race condition queue (F-04) + tài liệu (F-05/F-07) | **COMPLETED** | Người dùng duyệt phạm vi hẹp này (không duyệt Phase 4/6) bằng "tiếp tục" |
| Phase 4 | Tách `services/` thành domain packages | **COMPLETED** | Người dùng chọn làm dù audit khuyến nghị không làm — xem ghi chú bên dưới |
| Phase 5 | Test kiến trúc tự động (chặn import sai ra ngoài adapters) | **COMPLETED** | Làm cùng Phase 3 (độc lập với Phase 4) — `tests_ext/test_architecture_rules.py` |
| Phase 6 | Tổ chức lại `frontend/` hoặc `logistics_ext/web/` theo feature/component | **NOT STARTED** (người dùng quyết định giữ nguyên, 2026-12-17) | Khuyến nghị: KHÔNG làm — người dùng đồng ý |

**Chi tiết Phase 3 đã làm** (chỉ chạm `logistics_ext/` + tài liệu, không chạm `app/`/`src/`/`frontend/`):
- F-01/F-02: `services/simulation.py`, `services/reopt.py`, `services/zones.py` đổi sang import
  từ `adapters/legacy_eta.py` (nơi này re-export lại các hàm/class cần dùng) thay vì import thẳng
  `app.services.*`, `osm.routing.*`, `delay_risk_detector`, `trip_tracker` — không đổi hành vi.
- F-03: 3 câu SQL trong `api/auth.py` (`list_users`/`list_customers`/`list_shippers`) chuyển
  thành `services/accounts.list_all_users`/`list_customers`/`list_shippers`.
- F-04: `core/db.py` thêm `ExtDB.after_commit(fn)` — hoãn chạy `fn` tới sau khi `db.tx()` hiện tại
  commit thành công (chạy ngay nếu không có tx nào đang mở); `services/notifications.notify()`
  dùng hàm này để hoãn `notification_queue.enqueue(...)`, sửa đúng race condition đã tự ghi nhận.
  Thêm 2 test mới trong `tests_ext/test_message_queue.py` xác nhận hành vi dưới rollback.
- F-05: thêm ghi chú vận hành về `EXT_SECRET` vào `backend/logistics_ext/README.md`.
- F-07: thêm mục "Ba cơ chế rủi ro trễ" vào `docs/extension.md`.
- Phase 5: `tests_ext/test_architecture_rules.py` (test AST tĩnh, không chạy code) chặn
  `services/*.py` import thẳng `app`/`osm`/`delay_risk_detector`/`trip_tracker` trong tương lai.
- Kiểm chứng: `pytest tests -q` 372 passed; `pytest tests_ext -q` 110 passed (92 cũ + 18 mới).

**Chi tiết Phase 4 đã làm** (được người dùng duyệt riêng, sau khi nghe lại chi phí/rủi ro — audit
vẫn khuyến nghị KHÔNG làm ở quy mô này, nhưng người dùng muốn theo đúng kiến trúc đích mong muốn
ban đầu):
- `services/accounts.py` tách thành `services/authentication/service.py` (đăng ký/đăng nhập/token/
  khách hàng) + `services/fleet_management/shipper_profile_service.py` (hồ sơ shipper) — đúng
  nhận xét ở `backend-architecture.md` mục 2 (file phục vụ 2 domain).
- `lifecycle.py`, `notifications.py`, `idempotency.py` chuyển vào `services/shared/` (dùng chung
  liên domain, không thuộc riêng 1 domain — theo đúng mục 2 của `backend-architecture.md`).
- 10 file còn lại đổi tên + chuyển vào domain tương ứng (xem cấu trúc trong
  `backend/logistics_ext/README.md`): `fleet_management` (vehicles_service, zones_service),
  `shipment_management` (orders_service), `route_optimization` (routes_service, reopt_service,
  vrp_service), `tracking` (service.py), `risk_management` (alerts_service, exceptions_service),
  `decision_support` (simulation_service, audit_service).
- Cập nhật toàn bộ import trong `api/*.py`, `main.py`, `tests_ext/*.py`; `test_architecture_rules.py`
  đổi `glob` → `rglob` để vẫn quét hết file service dù đã nằm trong thư mục con.
- Không đổi hành vi API — chỉ đổi vị trí + tên file/import. Không chạm `app/`, `src/`, `frontend/`.
- Kiểm chứng: `pytest tests -q` 372 passed; `pytest tests_ext -q` 110 passed; coverage
  `logistics_ext` 93% (≥85% CI yêu cầu).

**Phase 6 — quyết định cuối cùng (2026-12-17)**: sau khi nghe phân tích ưu/nhược (bao gồm cả góc
nhìn "doanh nghiệp thực tế làm thế nào" — xem thảo luận cùng ngày), người dùng chọn **giữ nguyên**
cả `frontend/` (page-based, không chuyển feature-based) và `logistics_ext/web/` (vanilla JS theo
vai trò, không ép cấu trúc modules/components kiểu React) — đúng khuyến nghị của audit. Không có
thay đổi code nào cho Phase 6. Kế hoạch migration 9 phần (Phase 0-6) coi như đã khép lại: 4/6 phase
hoàn thành (0, 1, 2, 3+5 gộp chung đợt, và 4), Phase 6 dừng ở "không làm" theo lựa chọn của người
dùng.

Nếu trong tương lai `app/`, `src/`, `eta_model/`, `data/`, `gps_data/` hoặc `frontend/` (vùng bảo
vệ) cần thay đổi, vẫn áp dụng quy tắc cũ: phải hỏi và được phê duyệt riêng, từng thay đổi cụ thể.

Cập nhật lần cuối: 2026-12-17, sau khi hoàn thành Phase 0-2 (đọc/audit), Phase 3+5 (triển khai
phạm vi hẹp đã được duyệt), Phase 4 (tách domain packages, người dùng chọn làm dù audit khuyến nghị
khác), và quyết định cuối cùng không làm Phase 6.
