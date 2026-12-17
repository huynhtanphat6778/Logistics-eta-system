# Kế hoạch di trú (Phase 3 trở đi) — TÙY CHỌN, CHƯA ĐƯỢC PHÊ DUYỆT

> **Toàn bộ nội dung từ Phase 3 trở xuống đều ở trạng thái WAITING FOR APPROVAL.** Không việc nào
> dưới đây được thực hiện cho tới khi người dùng phê duyệt rõ ràng, từng phase một (không phê
> duyệt gộp "toàn bộ kế hoạch" một lần — đặc biệt với bất kỳ phase nào chạm tới `app/`/`src/`).

## Quan điểm tổng — đọc trước khi đọc chi tiết từng phase

Đây là một đồ án tốt nghiệp quy mô vừa (~3100 dòng service mở rộng, 464 test, 1 người/nhóm nhỏ
phát triển), KHÔNG phải một hệ thống enterprise nhiều đội. Audit ở Phase 1 không tìm thấy nợ kỹ
thuật nghiêm trọng — vi phạm kiến trúc đáng kể nhất (F-01) có thể sửa trong vài giờ. Vì vậy:

**Khuyến nghị thẳng: phần lớn một "kế hoạch tái kiến trúc enterprise" đầy đủ (tách domain packages,
event bus nội bộ, CSDL theo domain, kiểm tra kiến trúc tự động, v.v.) là QUÁ MỨC CẦN THIẾT
(over-engineering) cho quy mô và mục đích của dự án này.** Một đồ án được chấm điểm, bảo trì bởi
1-2 người, không có áp lực nhiều đội làm việc song song trên cùng module, không có kế hoạch mở rộng
hạ tầng — không có động lực kinh tế để trả giá cho sự phức tạp của kiến trúc đa domain.

Việc thực sự đáng làm — phần "20%" — là dọn 2 vi phạm thật (F-01, F-04) và vài việc ghi tài liệu
rẻ tiền (F-05, F-07). Phần còn lại nên **để nguyên** trừ khi dự án thực sự lớn lên (nhiều người
cùng code song song, hoặc chuẩn bị bàn giao cho một đội vận hành khác).

## Phase 3 — Dọn 2 vi phạm thật (KHUYẾN NGHỊ LÀM, giá trị/chi phí tốt nhất)

**3.1 — Gộp các import `app/`/`src/` còn sót vào `adapters/legacy_eta.py` (F-01, F-02)**
- Phạm vi: `services/simulation.py`, `services/reopt.py`, `services/zones.py` — chỉ đổi *nơi*
  import, không đổi hành vi.
- Rủi ro: Thấp. Công sức: S (nửa ngày, có 92 test tích hợp xác nhận ngay nếu sai).
- **Không chạm `app/`/`src/`** — chỉ thêm hàm bọc trong `adapters/legacy_eta.py` rồi đổi 3 file
  service sang gọi qua đó. Không cần phê duyệt đặc biệt kiểu "sửa code gốc" vì không đổi file nào
  trong vùng bảo vệ.
- Kèm theo: dọn SQL trực tiếp trong `api/auth.py` (F-03), cùng tinh thần dọn vi phạm quy tắc tầng.

**3.2 — Sửa race condition enqueue-trước-commit (F-04)**
- Phạm vi: `core/queue.py` + mọi nơi gọi `enqueue()` bên trong `db.tx()`.
- Rủi ro: Trung bình (cần rà soát hết các điểm gọi, không chỉ sửa 1 hàm).
- Công sức: M (1-2 ngày, bao gồm viết lại test cho `test_message_queue.py` để xác nhận hành vi mới
  dưới rollback).
- Ở quy mô hiện tại (SQLite 1 tiến trình, lưu lượng thấp), đây là lỗi thật nhưng hậu quả nhẹ — vẫn
  đáng làm vì chi phí vừa phải và là một bug thật, không phải cải tiến thẩm mỹ.

**3.3 — Việc ghi tài liệu rẻ tiền (F-05, F-07)**
- Thêm 1 đoạn vào README vận hành về `EXT_SECRET`; thêm 1 đoạn vào `docs/extension.md` giải thích
  3 cơ chế "rủi ro trễ". Vài giờ, không rủi ro.

→ **Tổng Phase 3: khoảng 2-3 ngày công sức, rủi ro thấp-trung bình, giá trị thực tế rõ ràng.**

## Phase 4 — Tách domain packages cho `logistics_ext/services/` (CÂN NHẮC KỸ, có thể KHÔNG LÀM)

Đây là phần được mô tả chi tiết ở `docs/architecture/backend-architecture.md` mục 3. Phân tích
chi phí/lợi ích trung thực:

**Lợi ích thực tế nếu làm**: dễ định vị code hơn một chút khi dự án lớn hơn 2-3 lần quy mô hiện
tại; biên giới domain rõ hơn cho người review/chấm điểm.

**Chi phí thực tế nếu làm**:
- 6/15 file service (`accounts`, `lifecycle`, `routes`, `reopt`, `exceptions`, `simulation`) phục
  vụ nhiều hơn 1 domain một cách tự nhiên (xem bảng ở `backend-architecture.md`) — tách sẽ tạo ra
  import chéo package nhiều hơn số lượng import hiện tại trong 1 package phẳng.
- Phải sửa lại toàn bộ import trong 92 test tích hợp hiện có + rủi ro gãy test trong lúc chuyển
  (dù bản thân hành vi API không đổi).
- `lifecycle.py` và `notifications.py`/`idempotency.py` buộc phải ở một vị trí "dùng chung" nào đó
  dù chọn cấu trúc nào — tức là domain package thuần tuý (mỗi domain một thư mục độc lập hoàn
  toàn) không thực sự đạt được, chỉ là domain-package-với-một-thư-mục-shared, phức tạp hơn hiện
  trạng mà không triệt để hơn bao nhiêu.
- Yêu cầu CI coverage ≥85% cho `logistics_ext` vẫn tính theo toàn gói — tách domain không tự động
  cải thiện con số này, chỉ đổi cách tổ chức file.

**Khuyến nghị**: **KHÔNG làm Phase 4** ở quy mô hiện tại của dự án. Chỉ cân nhắc lại nếu một trong
các điều kiện sau xảy ra thật: (a) số dòng `services/` vượt quá ~6000-8000 dòng (gấp đôi-gấp ba
hiện tại), (b) có từ 2 người trở lên code song song thường xuyên đụng conflict trên cùng file
phẳng, hoặc (c) dự án chuyển sang vận hành thật, cần bàn giao cho người khác bảo trì theo domain
rõ ràng. Nếu không có điều kiện nào trong 3 điều trên, việc tách domain là chi phí thật (thời
gian, rủi ro gãy test) đổi lấy lợi ích chủ yếu mang tính thẩm mỹ.

## Phase 5 — Kiểm tra kiến trúc tự động (test chống vi phạm import) — RẺ, CÓ THỂ LÀM BẤT KỲ LÚC NÀO

Thêm 1 test kiểu `test_architecture_rules.py` (ý tưởng đã phác ở
`docs/architecture/module-dependencies.md` mục 3) để quy tắc "chỉ qua adapters" không bị vi phạm
lại sau khi Phase 3.1 dọn xong. Rẻ (1 file test, < nửa ngày), rủi ro gần như 0, giá trị phòng ngừa
lâu dài. **Khuyến nghị làm, bất kể có làm Phase 4 hay không** — độc lập hoàn toàn với quyết định
tách domain.

## Phase 6 — Tổ chức lại `frontend/` React hoặc `logistics_ext/web/` — KHÔNG KHUYẾN NGHỊ

Đã phân tích chi tiết ở `docs/architecture/frontend-architecture.md`:
- `frontend/` (11 trang, page-based) đã hợp lý cho quy mô hiện tại — không cần "feature folders".
- `logistics_ext/web/` (650 dòng vanilla JS) ép vào cấu trúc kiểu React (`modules/components/
  hooks/stores`) là sai hướng — nó framework-free có chủ đích, ranh giới theo vai trò
  (staff/shipper/customer) vừa mới được làm đúng ở PR gần nhất.

**Khuyến nghị: không làm Phase 6.** Nếu có việc frontend đáng làm, đó là sửa 9 cảnh báo ESLint
hiện có (code fix nhỏ, không phải tái cấu trúc) — nằm ngoài phạm vi đọc-only của nhiệm vụ này.

## Bảng tổng hợp quyết định

| Phase | Nội dung | Khuyến nghị | Công sức | Rủi ro |
|---|---|---|---|---|
| 3.1 | Dọn import vi phạm adapter (F-01, F-02, F-03) | **LÀM** | S | Thấp |
| 3.2 | Sửa race condition queue (F-04) | **LÀM** | M | Trung bình |
| 3.3 | Tài liệu hoá EXT_SECRET + 3 cơ chế rủi ro trễ (F-05, F-07) | **LÀM** | S | — |
| 4 | Tách `services/` thành domain packages | **KHÔNG LÀM** (trừ khi quy mô tăng 2-3 lần) — *đã làm 2026-12-17 theo yêu cầu người dùng, xem `docs/migration/progress.md`* | L | Trung bình-Cao |
| 5 | Test kiến trúc tự động chống import sai | **LÀM** (độc lập với Phase 4) | S | Thấp |
| 6 | Tổ chức lại frontend/web theo "feature/component" | **KHÔNG LÀM** | — | — |

**Tóm lại cho một thẩm định đồ án**: hệ thống đã ở trạng thái tốt. Việc đáng bỏ công nhất là Phase
3 (vài ngày), gần như không cần Phase 4 hay 6. Đây là một đánh giá có chủ ý hoài nghi với các kế
hoạch "tái kiến trúc toàn diện" — mục tiêu là dùng đúng công sức cho đúng quy mô bài toán, không
phải tối đa hoá số phase trong tài liệu.

---

## Cập nhật `docs/migration/progress.md`

Trạng thái sau khi hoàn thành Phase 0-2 (nhiệm vụ này):

| Phase | Trạng thái |
|---|---|
| Phase 0 — Baseline | COMPLETED |
| Phase 1 — Audit kiến trúc | COMPLETED |
| Phase 2 — Thiết kế kiến trúc đích | COMPLETED |
| Phase 3 — Dọn vi phạm adapter + race condition + tài liệu | WAITING FOR APPROVAL |
| Phase 4 — Tách domain packages | WAITING FOR APPROVAL (khuyến nghị: không làm trừ khi quy mô đổi) |
| Phase 5 — Test kiến trúc tự động | WAITING FOR APPROVAL |
| Phase 6 — Tổ chức lại frontend/web | WAITING FOR APPROVAL (khuyến nghị: không làm) |
