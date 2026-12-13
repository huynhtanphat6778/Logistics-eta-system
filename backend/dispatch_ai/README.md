# Phần mở rộng: AI điều phối (dispatch_ai)

Lấy cảm hứng từ các tính năng của một CRM tham khảo (crm-naai: bảng "Hôm nay", trích xuất dữ liệu
bằng AI, trợ lý hỏi-đáp xác nhận trước khi ghi, phân quyền, thùng rác, xuất Excel) và điều chỉnh
cho đúng bài toán logistics của đồ án.

Gói này **chạy cạnh** hệ thống ETA có sẵn và **không sửa** `app/`, `src/`, `eta_model/`, `data/`,
`gps_data/`, `frontend/` hay `logistics_ext/`. Nó chỉ đọc qua `adapters/legacy_trips.py` (duy nhất
nơi gọi vào `app.services.trip_state_service`) và lưu dữ liệu riêng vào SQLite
(`DISPATCH_DB_PATH`, mặc định `dispatch_ai/core/data/dispatch_ai.db`).

## Chạy
```bash
cd backend
pip install -r requirements.txt
# (tuỳ chọn) để bật trích xuất/trả lời bằng AI thay vì luật heuristic:
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn dispatch_ai.main:app --port 8000
```
- Giao diện: http://127.0.0.1:8000/dispatch/ — API: http://127.0.0.1:8000/docs (nhóm "Điều phối: …").
- `dispatch_ai.main` nạp đủ cả 3 lớp: hệ thống ETA gốc (`/api/v1`), quản lý giao hàng nhiều điểm
  (`/ext`), và AI điều phối (`/dispatch`). Có thể chạy riêng từng lớp bằng `app.main:app` hoặc
  `logistics_ext.main:app` như trước nếu không cần các lớp phía sau.

## Cấu trúc mã (phân tầng, giống logistics_ext)
```
dispatch_ai/
  core/       config, errors, db (3 bảng)          <- không phụ thuộc tầng khác
  adapters/   legacy_trips.py                      <- DUY NHẤT nơi import từ app/
  services/   today, extraction, assistant, access, reports   <- nghiệp vụ
  schemas/    Pydantic request/response
  api/        router FastAPI: today, reports, ask, mcp
  web/        index.html, app.js, styles.css (HTML/JS thuần, không sửa frontend React)
  main.py     app = logistics_ext.main.app (đã gồm app gốc) + router /dispatch/api + giao diện /dispatch
```

## 4 tính năng (đối chiếu ý tưởng từ crm-naai)
| # | Ý tưởng tham khảo | Áp dụng cho logistics |
|---|---|---|
| 1 | "Hôm nay" / daily briefing | `GET /dispatch/api/today`: chuyến **quá hạn**, **sắp đến hạn** (≤ `DISPATCH_DUE_SOON_MIN` phút, mặc định 60), và **im lặng** (không có điểm GPS mới quá `DISPATCH_SILENT_MIN` phút, mặc định 30) |
| 2 | AI trích xuất dữ liệu từ tin nhắn/ảnh chụp | `POST /dispatch/api/delay-reports`: shipper gửi tin nhắn tự do (vd. "em kẹt xe, trễ 15 phút"); hệ thống dùng Anthropic API (nếu có `ANTHROPIC_API_KEY`) để tách **lý do** + **số phút trễ ước tính**, tự rơi về luật từ khoá (rule-based) nếu không có khoá hoặc API lỗi |
| 3 | "Hỏi CRM" — hỏi đáp, đề xuất trước khi ghi | `POST /dispatch/api/ask`: hỏi bằng tiếng Việt tự nhiên ("chuyến nào đang im lặng?"); nếu câu hỏi ngụ ý hành động ghi dữ liệu (vd. soạn tin cho khách), hệ thống chỉ tạo **đề xuất `pending`** — phải gọi `POST /ask/{id}/confirm` mới được coi là chính thức (`POST /ask/{id}/reject` để huỷ) |
| 4 | Phân quyền, Trash + Export, MCP | Header `X-Role: driver\|manager` + `X-Vehicle-Id` lọc dữ liệu theo xe (tài xế chỉ thấy chuyến/báo cáo của xe mình); `DELETE /delay-reports/{id}` xoá mềm vào thùng rác (`GET /trash`, `POST /trash/{id}/restore`, tự hết hạn sau `DISPATCH_TRASH_DAYS` ngày — mặc định 30); `GET /delay-reports/export` xuất Excel (CSV nếu thiếu `openpyxl`); `GET /mcp/resources*` khung tài nguyên chỉ-đọc theo hình dạng MCP |

## Giới hạn có chủ đích
- Phân quyền là lọc theo header (`X-Role`/`X-Vehicle-Id`), **không** phải hệ xác thực đăng nhập
  thứ hai — `logistics_ext` đã có hệ tài khoản/JWT riêng của nó; dispatch_ai chỉ thêm lớp lọc dữ
  liệu theo vai trò, tránh trùng lặp cơ chế đăng nhập.
- `/mcp/resources*` là khung sườn (scaffold) JSON chỉ-đọc theo đúng hình dạng MCP resource
  (`uri`/`name`/`mimeType`/`text`), chưa phải MCP server đầy đủ (stdio/SSE) — có thể bọc thêm
  bằng gói `mcp` sau này mà không cần sửa lại các hàm nghiệp vụ.
- Đề xuất "soạn tin nhắn cho khách" chỉ lưu nội dung nháp, hệ thống chưa có kênh gửi tin nhắn thật
  (email/SMS) nên "xác nhận" nghĩa là chốt nội dung chính thức, chưa phải gửi đi.

## Kiểm thử
```bash
cd backend
OSRM_BASE_URL=http://127.0.0.1:9 python -m pytest tests_dispatch_ai -q -c pytest_dispatch_ai.ini --cov=dispatch_ai
# bộ test gốc và tests_ext (không đổi)
OSRM_BASE_URL=http://127.0.0.1:9 TRIP_DB_PATH=:memory: python -m pytest -q
OSRM_BASE_URL=http://127.0.0.1:9 python -m pytest tests_ext -q -c pytest_ext.ini
```
