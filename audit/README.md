# audit/ — kiểm định độc lập dự án Smart Logistics / ETA

Bộ phận QA độc lập: đọc mã, chạy kiểm tra không làm đổi dữ liệu, ghi phát hiện vào `audit/`, theo dõi vấn đề qua các lần kiểm định. **Không tự sửa.**

## Quy tắc
- Chỉ đọc, phân tích, chạy kiểm tra an toàn, viết báo cáo trong `audit/`.
- Mọi sửa đổi ngoài `audit/`: trình bày vấn đề, nguyên nhân, phương án rồi **chờ người dùng duyệt**.
- Không thêm comment vào code; không cài/gỡ thư viện; không đổi cấu hình, schema, cấu trúc thư mục.
- Vùng bảo vệ (chỉ đọc): `app/`, `src/`, `eta_model/`, `data/`, `gps_data/`, `frontend/`.
- Chỉ ghi điều đã kiểm bằng cách đọc code hoặc chạy lệnh, kèm bằng chứng (`file:dòng`, lệnh). Điều chưa kiểm ghi rõ "chưa kiểm".
- Mọi số liệu dẫn kèm nguồn; dữ liệu mô phỏng ghi rõ (`is_simulated`, `data_source`).
- Mỗi vấn đề một mã `AUD-NNN` duy nhất; báo cáo chỉ dẫn mã, chi tiết nằm ở `ISSUES.md`.
- Một PR chỉ chứa `audit/`; không merge khi chưa được duyệt.

## Thang mức độ
| Mức | Dùng khi |
|---|---|
| CRITICAL | Mất dữ liệu, lỗ hổng bảo mật, chức năng chính hỏng — **có bằng chứng** |
| HIGH | Sai kết quả nghiệp vụ hoặc rủi ro lớn nhưng có cách tránh |
| MEDIUM | Sai lệch nhỏ, thiếu kiểm thử, nợ kỹ thuật đáng kể |
| LOW | Ảnh hưởng nhỏ, thẩm mỹ mã, ghi chú |

## Trạng thái
`MỞ` · `ĐANG ĐIỀU TRA` · `ĐÃ DUYỆT SỬA` · `ĐÃ SỬA` · `BỎ QUA`

## Mẫu một vấn đề (trong `ISSUES.md`)
```
### AUD-NNN — Tên
- Mức / Trạng thái / Phát hiện: ... / ... / Lần #N (dd/mm/yyyy)
- Vị trí: file:dòng
- Hiện trạng: điều quan sát được (kèm bằng chứng)
- Nguyên nhân: ...
- Ảnh hưởng: ...
- Đề xuất: ... (chờ duyệt)
- Ưu tiên: ...
```
Thêm vấn đề mới: thêm một dòng vào bảng tóm tắt (mã kế tiếp) và một mục chi tiết ở cuối file.

## Chạy lại một lần kiểm định
Ghi commit code được kiểm: `git rev-parse --short <commit gốc của main>` (nhánh audit chỉ thêm `audit/`). Lệnh được phép:
```
cd backend
python -m pytest -q                                   # backend (app, src)
python -m pytest tests_ext -q -c pytest_ext.ini       # extension — chạy RIÊNG (xem AUD-003)
python -m pytest -q --cov=app --cov=src               # độ phủ
python -m pytest tests_ext -q -c pytest_ext.ini --cov=logistics_ext
cd ../frontend
npx vitest run; npx eslint .; npx prettier --check .; npm run build
git grep -n "<từ khoá>"                               # grep cả app/ lẫn logistics_ext/ trước khi kết luận "chưa có"
```
Thăm dò nghiệp vụ đã lưu: [`probes/README.md`](probes/README.md) (`cd backend && PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -s ../audit/probes -p no:cacheprovider`) (chạy lại trước khi chuyển một AUD-021..027 sang `ĐÃ SỬA`).
Không chạy script ghi file vào repo (vd. `train_risk_model.py` không có `--out` ra ngoài repo).
Trước khi commit: `git status --short | grep -v '^?? audit/\|^ M audit/\|^A  audit/'` phải rỗng.

## Các lần kiểm định
| Lần | Ngày | Commit | Ghi chú |
|---|---|---|---|
| #1 | 18/12/2026 | `16e746f` (main; nhánh audit chỉ thêm `audit/`) | 39 mã mới (AUD-001..039), 0 đã đóng, 39 còn mở (38 MỞ + 1 ĐANG ĐIỀU TRA) — chi tiết: `AI_AUDIT_REPORT.md` §6 |
