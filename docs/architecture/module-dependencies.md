# Quy tắc phụ thuộc giữa module — kiến trúc đích

> **Trạng thái (cập nhật 19/12/2026, AUD-018):** đã áp dụng tới Phase 4. `services/` nay tách thành 8 gói con
> (`authentication`, `decision_support`, `fleet_management`, `risk_management`, `route_optimization`,
> `shared`, `shipment_management`, `tracking`); tên file phẳng cũ (`orders.py`, `routes.py`, `reopt.py`, `accounts.py`...)
> trong tài liệu này là tên trước Phase 4, nay là `orders_service.py`, `routes_service.py`, `reopt_service.py`,
> `authentication/service.py`... Các vi phạm F-01..F-04 đã được dọn ở Phase 3: ngoài `adapters/legacy_eta.py` và
> `main.py:19` không còn import `app`/`src` từ `logistics_ext/`. Chỗ nào dưới đây ghi "VI PHẠM F-01" là ảnh chụp
> lịch sử trước khi dọn.


> Thiết kế tương lai; áp dụng ngay cả khi KHÔNG tách domain (xem `migration-plan.md`), vì đây là
> các quy tắc kỷ luật phụ thuộc, độc lập với việc có tổ chức lại thư mục hay không.

## 1. Quy tắc một chiều (giữ nguyên, củng cố thêm)

```
web/ (HTML/JS tĩnh — hiển thị thuần, KHÔNG nghiệp vụ)
  │  fetch() tới /ext/api/* và /api/v1/* (frontend React) hoặc chỉ /ext/api/* (web tĩnh)
  v
api/ (router FastAPI — mỏng: parse request, require(role), gọi 1 service, guard() lỗi)
  │  KHÔNG viết SQL (ngoại lệ hiện tại: api/auth.py 3 chỗ — xem F-03, nên dọn)
  v
services/ (nghiệp vụ + SQL qua core/db.py; KHÔNG import fastapi.Request/Response)
  │                                              │
  │  dùng chung                                  │  CHỈ được gọi vùng bảo vệ qua adapters/
  v                                              v
core/ (config, errors, db, security,      adapters/legacy_eta.py (điểm cầu nối DUY NHẤT)
       ratelimit, queue — không phụ thuộc           │
       ngược lại services/ hay api/)                v
                                            app/ + src/ (vùng bảo vệ — chỉ sửa khi có
                                                         phê duyệt rõ ràng, từng thay đổi)
```

**Thay đổi so với hiện tại**: gạch nối `services/ → app/+src/` (đường tắt, hiện có ở F-01) cần
được xoá, toàn bộ phải đi qua `adapters/`. Đây là khác biệt DUY NHẤT giữa sơ đồ đích và thực tế đo
được ở Phase 0 (xem `current-dependency-map.md` mục 5) — mọi quy tắc khác đã đúng.

## 2. Quy tắc giữa các domain nghiệp vụ (áp dụng dù tách thư mục hay không)

1. Không domain nào được viết SQL trực tiếp vào bảng "thuộc" domain khác — ví dụ `vrp.py`
   (multi_stop) không tự INSERT vào bảng `routes`, mà gọi lại `routes.create_route()`
   (transportation) — đây **đã đúng** trong code hiện tại, giữ nguyên nguyên tắc này.
2. `lifecycle.py` (máy trạng thái đơn hàng) và `notifications.py`/`idempotency.py` là thành phần
   dùng chung liên domain — không gán riêng cho một domain, mọi domain đều được phép gọi thẳng.
3. Một domain kích hoạt hành vi của domain khác qua lời gọi hàm trực tiếp (ví dụ: báo sự cố xe
   hỏng trong `exceptions.py` → trigger `reopt.py` tính lại tuyến), KHÔNG qua event bus/message
   queue nghiệp vụ — ở quy mô 1 tiến trình SQLite hiện tại, thêm một lớp message bus nghiệp vụ giữa
   các domain là phức tạp hoá không cần thiết. `core/queue.py` chỉ nên dùng cho việc KHÔNG cần kết
   quả đồng bộ ngay (gửi thông báo), không dùng cho luồng nghiệp vụ chính.
4. `audit.py` được gọi từ nhiều domain (tạo tuyến, duyệt/từ chối reopt, báo/xử lý sự cố) — đúng vai
   trò cross-cutting, không nên bị kéo vào riêng domain `decision_support`.

## 3. Kiểm tra tuân thủ tự động (đề xuất, chưa triển khai)

Nếu muốn, có thể thêm một test kiến trúc đơn giản vào `tests_ext/` (không cần công cụ ngoài) kiểu:

```python
# tests_ext/test_architecture_rules.py (Ý TƯỞNG — chưa viết, chỉ ghi nhận đề xuất)
import ast, pathlib

def test_only_adapters_import_app_or_src():
    services_dir = pathlib.Path("logistics_ext/services")
    for f in services_dir.glob("*.py"):
        tree = ast.parse(f.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mod = (node.module or "") if isinstance(node, ast.ImportFrom) else ",".join(a.name for a in node.names)
                assert not mod.startswith(("app", "osm", "delay_risk_detector", "trip_tracker", "multistop_optimizer")), \
                    f"{f.name} import trực tiếp '{mod}' — phải qua adapters/legacy_eta.py"
```

Đây là cách rẻ nhất (1 test, chạy trong CI hiện có, không thêm công cụ) để quy tắc "chỉ qua
adapters" không bị vi phạm lại trong tương lai sau khi dọn F-01 — **đề xuất đưa vào Phase 3 nếu
được phê duyệt**, không triển khai ở đây vì nhiệm vụ này chỉ đọc.
