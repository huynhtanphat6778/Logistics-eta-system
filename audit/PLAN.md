# AI Project Audit — thiết kế đã duyệt và kế hoạch thực hiện

> Dành cho người/agent thực hiện: làm lần lượt từng task, đánh dấu `- [ ]`. Quy trình: Superpowers
> (executing-plans) + Ponytail (gọn nhất mà đủ).

## Thiết kế đã duyệt (18/12/2026)

**Mục đích.** Một bộ phận QA độc lập cho toàn dự án Smart Logistics/ETA: đọc toàn bộ mã nguồn, chạy các kiểm
tra không làm đổi dữ liệu, ghi phát hiện vào báo cáo riêng, theo dõi vấn đề qua các lần kiểm định. **Không tự sửa.**

**Quy tắc (thay thế mọi ủy quyền sửa code trước đây):** chỉ đọc, phân tích, chạy kiểm tra an toàn, viết báo cáo
trong `audit/`. Mọi sửa đổi ngoài `audit/` phải trình bày vấn đề, nguyên nhân, phương án rồi **chờ người dùng
duyệt**. Không thêm comment vào code, không cài/gỡ thư viện, không đổi cấu hình, schema, cấu trúc thư mục.
Vùng bảo vệ chỉ đọc: `app/`, `src/`, `eta_model/`, `data/`, `gps_data/`, `frontend/`.

**Cách làm đã chọn.** Thư mục `audit/` ở gốc repo (không dùng `docs/report/` — đã chứa báo cáo mô hình) gồm 7
báo cáo theo đề bài + `ISSUES.md` (sổ vấn đề, mã cố định `AUD-NNN`) + `README.md` (quy tắc, cách chạy lại).
Các cách đã cân nhắc và bỏ: (1) mở rộng `docs/migration/phase-01-architecture-audit.md` — chỉ phủ
`logistics_ext`, trộn với tài liệu di trú; (2) công cụ tự động kiểm định (script/CI) — đề bài cần đánh giá nghiệp
vụ mà máy không tự làm được, và cài linter mới vi phạm quy tắc "không cài thư viện". Quy trình được lưu thành
skill `project-audit` để lần sau làm y hệt.

**Mỗi vấn đề có đủ:** tên · vị trí (file:dòng) · hiện trạng · nguyên nhân · ảnh hưởng · đề xuất · ưu tiên;
mức CRITICAL / HIGH / MEDIUM / LOW; trạng thái `MỞ / ĐÃ DUYỆT SỬA / ĐÃ SỬA / BỎ QUA`; lần kiểm định phát hiện.
Chỉ ghi điều đã kiểm bằng cách đọc code hoặc chạy lệnh (ghi bằng chứng); điều chưa kiểm ghi rõ "chưa kiểm".

**Ngoài phạm vi lần đầu:** sửa bất kỳ vấn đề nào; đánh giá giao diện thẩm mỹ; dữ liệu trên máy người dùng
(vụ mất tài khoản — chờ kết quả lệnh PowerShell, ghi vào sổ ở trạng thái "đang điều tra").

## Ràng buộc chung
- Chỉ tạo/sửa file trong `audit/`. Kiểm tra trước khi commit: `git status --short | grep -v '^?? audit/\|^ M audit/\|^A  audit/'` phải rỗng.
- Lệnh được chạy: pytest (backend `tests`, `tests_ext` chạy riêng), `pytest --cov` (pytest-cov có sẵn), vitest, eslint, prettier --check, build frontend, grep/git. Không chạy script ghi file vào repo (vd. `train_risk_model.py` không `--out` ra ngoài repo).
- Mỗi lần kiểm định ghi commit được kiểm (`git rev-parse --short HEAD`).
- Một PR chỉ chứa `audit/`; **không merge khi chưa được duyệt**.

## Điểm dễ sai (Review Focus)
- Báo cáo nói một chức năng "chưa có" mà thực ra có ở nơi khác (`app/` vs `logistics_ext/`) → grep cả hai trước khi kết luận.
- Phát hiện trùng nhau giữa các báo cáo → mỗi vấn đề một mã `AUD`, báo cáo chỉ dẫn mã, chi tiết nằm ở `ISSUES.md`.
- Coi dữ liệu mô phỏng là thật → mọi số liệu dẫn kèm nguồn (`is_simulated`, `data_source`).
- Lặp lại vấn đề đã biết như mới → đối chiếu `docs/migration/phase-01-architecture-audit.md` (F-xx) và review 18/12; ghi "đã biết từ …".
- Mức độ thổi phồng → CRITICAL chỉ dành cho mất dữ liệu, bảo mật, chức năng chính hỏng có bằng chứng.

---

### Task 1: Khung `audit/` + sổ vấn đề
**Files:** tạo `audit/README.md`, `audit/ISSUES.md`.
- [x] README: quy tắc ở trên, thang mức độ, mẫu một vấn đề, cách chạy lại một lần kiểm định (danh sách lệnh).
- [x] ISSUES.md: bảng tóm tắt (mã · tên · mức · trạng thái · báo cáo · lần phát hiện) + mục chi tiết theo mẫu 7 trường.
- [x] Nạp sẵn các vấn đề đã biết: 2 điểm tồn từ review 18/12 (nhịp dự phòng với điểm thất bại; tile OpenGIS chưa kiểm thật), 4 test lỗi khi chạy chung 1 tiến trình, 5 điểm giao mô phỏng trên sông, vụ mất tài khoản (đang điều tra).

### Task 2: Thu thập bằng chứng nền (chỉ đọc)
**Files:** tạo `audit/evidence/2026-12-18.md`.
- [x] Ghi commit, số file/dòng theo thư mục, kết quả: `pytest tests`, `pytest tests_ext`, `pytest --cov` (tỷ lệ phủ theo package), vitest, eslint, prettier, build (kích thước chunk).
- [x] Bản đồ phụ thuộc thực tế: ai import ai (`grep -rn "^from\|^import"`) giữa `app/`, `src/`, `eta_model/`, `osm/`, `logistics_ext/`; frontend gọi endpoint nào (`grep` trong `frontend/src/services`), đối chiếu router backend.
- [x] Danh sách dữ liệu giả lập/hằng số minh hoạ đang được dùng (grep `is_simulated`, `illustrative`, `mock`, `demo`, `SAMPLE_`).

### Task 3: CODE_QUALITY_REPORT.md (mục A)
- [x] Trùng lặp (vd. hai bản Douglas–Peucker, các hàm `escapeHtml`, `haversine` nhiều nơi), code chết (hàm không ai gọi — grep), xử lý ngoại lệ nuốt lỗi (`except Exception: pass`), bảo mật (auth trên từng router, SQL ghép chuỗi, CORS, secret), khả năng bảo trì (file > 500 dòng, hàm dài).

### Task 4: ARCHITECTURE_REVIEW.md (mục B)
- [x] Đối chiếu kiến trúc mô tả trong `docs/architecture/*` với bản đồ phụ thuộc thật (Task 2); hai hệ thống ETA song song; vi phạm phân lớp; khả năng mở rộng (SQLite + trạng thái trong bộ nhớ, 1 worker, poll 12 giây).

### Task 5: BUSINESS_LOGIC_REVIEW.md (mục C)
- [x] Với 11 nghiệp vụ trong đề bài: mỗi mục ghi luồng thực tế (endpoint → service → dữ liệu), đúng/sai nghiệp vụ, liên kết với nghiệp vụ khác, hỗ trợ ra quyết định ra sao. Kiểm bằng đọc code + test hiện có.

### Task 6: FEATURE_GAP_REPORT.md (mục D)
- [x] Bảng 11 nghiệp vụ × trạng thái (Hoàn thiện / Chưa hoàn thiện / Chỉ có giao diện / Thiếu), bằng chứng mỗi ô; danh sách bổ sung theo ưu tiên.

### Task 7: DATA_INTEGRATION_REPORT.md (mục E)
- [x] Chất lượng/nhất quán dữ liệu (`data/`, `gps_data/`), luồng frontend ↔ backend ↔ DB (hợp đồng dữ liệu ngầm, vd. `order_id`/`order_code`), dịch vụ ngoài (OSRM demo, TomTom, OpenGIS) và lỗi khi chúng sập, dữ liệu mô phỏng đang thay cho dữ liệu thật.

### Task 8: IMPROVEMENT_ROADMAP.md + AI_AUDIT_REPORT.md
- [x] Roadmap: nhóm vấn đề `AUD` theo ưu tiên → các đợt sửa, mỗi đợt ghi việc cần người dùng duyệt.
- [x] AI_AUDIT_REPORT: tổng quan lần kiểm định #1 (commit, phạm vi, điểm số mức hoàn thiện theo nghiệp vụ, số vấn đề theo mức) + nhật ký các lần kiểm định.

### Task 9: Kiểm lại và bàn giao
- [ ] Tự đối chiếu: mỗi `AUD` có đủ 7 trường và bằng chứng; mỗi đường dẫn file:dòng trỏ đúng (script nhỏ chạy ngoài repo kiểm các tham chiếu tồn tại).
- [ ] Một reviewer độc lập (requesting-code-review) đọc lại báo cáo, xác minh ngẫu nhiên các phát hiện.
- [ ] Kiểm `git status` chỉ có `audit/`; mở PR; **chờ duyệt mới merge**.
- [ ] Đề xuất skill `project-audit` (thẻ lưu skill) để chạy lại các lần sau.
