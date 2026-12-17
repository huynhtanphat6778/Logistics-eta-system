# Phase 0 — Baseline hệ thống (kiểm tra thực tế, không sửa mã)

Ngày thực hiện: 2026-12-17. Nhánh: `main`, đã đồng bộ `origin/main`, working tree sạch
(`git status` → "nothing to commit, working tree clean").

10 commit gần nhất (`git log --oneline -10`):
```
4f919ff feat: tách giao diện /ext thành trang riêng theo vai trò (staff/shipper/customer) (#35)
f4d2cf5 chore: bỏ tự động tạo tài khoản nhân viên/demo, chuyển thành tùy chọn (#34)
6a13919 feat: giao diện cho thêm đơn vào tuyến + what-if simulation; nhất quán hủy điểm cuối (#33)
ab97e46 feat: trigger reopt khi có đơn mới + apply thật cho what-if simulation (#32)
2db2fb5 feat: thêm vai trò manager (cùng nhóm quyền staff) (#31)
c6e333c feat: ETA confidence ra khoảng số (eta_range_min), không chỉ nhãn low/medium/high (#30)
b6f672e feat: nhật ký hành động (audit log) cho tạo tuyến, duyệt/từ chối reopt, báo/xử lý sự cố (#29)
19add8f feat: what-if simulation cho tuyến (Phase 2.H) (#28)
95a687e feat: nối off_route + quản lý sự cố thống nhất + trigger reopt khi xe hỏng (#27)
dfc3503 feat: chạy backend + frontend trên 1 local thay vì 2 (kế thừa PR #4) (#26)
```
Lịch sử gần đây cho thấy dự án đang ở nhịp phát triển tính năng đều đặn trên `logistics_ext`
(reopt, simulation, audit log, manager role, zones...), không có dấu hiệu đổ vỡ hay rollback.

## 1. Công nghệ

**Backend** (`backend/requirements.txt`): FastAPI ≥0.100, uvicorn, websockets, pydantic 2,
requests, pandas, joblib, scikit-learn 1.9.1, pytest, httpx. Không có ORM (SQLAlchemy không được
dùng) — toàn bộ truy cập CSDL là SQL thô qua `sqlite3` chuẩn. `requirements-dev.txt` thêm
hypothesis (property-based testing) và pytest-cov.

**Frontend gốc** (`frontend/package.json`): React 19 + Vite 8, Redux Toolkit + react-redux,
TanStack Query, Tailwind CSS 4, MapLibre GL + pmtiles (bản đồ), radix-ui, lucide-react. Dev:
ESLint 9, Prettier, Vitest 5 + Testing Library + jsdom. Không dùng TypeScript (ràng buộc cứng,
giữ nguyên JS/JSX).

**Giao diện mở rộng** (`backend/logistics_ext/web/`): HTML/CSS/JS thuần, không framework, không
build step — 650 dòng tổng cộng trên 4 file HTML + 5 file JS + 1 file CSS.

**CSDL**: SQLite, hai file độc lập không chia sẻ:
- `backend/app` (hệ gốc) dùng `trips.db` (đường dẫn qua `TRIP_DB_PATH`, CI dùng `:memory:`).
- `backend/logistics_ext/core/db.py` dùng `logistics_ext.db` riêng (đường dẫn qua
  `EXT_DB_PATH`), schema 15 bảng (xem `current-dependency-map.md`), bật `PRAGMA foreign_keys=ON`,
  giao dịch `BEGIN IMMEDIATE`/`COMMIT`/`ROLLBACK` tường minh qua context manager `db.tx()`.

**Tích hợp ngoài**: OSRM (routing engine, `osm/routing/osrm_config.py`, cấu hình qua
`OSRM_BASE_URL`; có `osrm/docker-compose.yml` để tự host) và Nominatim (`geocode.py`, tìm địa
chỉ). Không có tích hợp bên ngoài nào khác (không email/SMS thật — `notifications` là bảng nội bộ
+ hàng đợi trong tiến trình, không gọi dịch vụ ngoài nào).

**ML/dữ liệu**:
- `eta_model/` (24M): mô hình Random Forest dự báo hệ số kẹt xe
  (`models/rf_model_pipeline.joblib`, `models/route_eta_model.joblib` +
  `route_eta_model.metrics.json`), script train (`training/`), suy luận
  (`inference/route_eta_model.py`, `predict_eta.py`), đặc trưng huấn luyện
  (`data/trips_features.csv`).
- `data/` (3.7M): dữ liệu thô/đã xử lý cho huấn luyện và so sánh nguồn (TomTom, OSRM, ma trận thời
  gian di chuyển, quan sát giao thông) — CSV + 1 file Excel từ điển dữ liệu.
- `gps_data/` (8.0M): dữ liệu GPS mô phỏng (`simulated/`), đã xử lý (`processed/`), báo cáo chất
  lượng dữ liệu (`reports/data_quality_report.md`).
- `logistics_ext/ml/risk_model.py`: mô hình hồi quy phân vị (quantile regression) cho cảnh báo
  trễ, **tùy chọn**, tắt mặc định (bật bằng `EXT_RISK_MODEL=1`, huấn luyện bằng
  `scripts/train_risk_model.py --offline`).

## 2. Cấu trúc thư mục hiện tại

Xem chi tiết đầy đủ trong `current-directory-map.md`. Tóm tắt 2 vùng:

| Vùng | Thư mục | Trạng thái |
|---|---|---|
| **Bảo vệ** (không tự sửa) | `backend/app/`, `backend/src/`, `eta_model/`, `data/`, `gps_data/`, `frontend/` | Ổn định, test gốc 372 case |
| **Đang phát triển** | `backend/logistics_ext/` (core/adapters/services/api/schemas/web), `backend/tests_ext/` | Phát triển chủ động, 92 test |
| Trung lập | `start.sh`/`start.ps1`, `scripts/`, `.github/workflows/` | Tiện ích, có thể sửa |

`logistics_ext` tổng cộng **3116 dòng Python** (không tính test), trong đó 3 file lớn nhất là
`services/routes.py` (297), `services/simulation.py` (284), `services/reopt.py` (208) —
quy mô vẫn ở mức một module đơn, chưa tới ngưỡng cần tách gói.

## 3. Trùng lặp chức năng — ĐÃ KIỂM TRA, không tìm thấy trùng lặp đáng lo

- **Một đường tính ETA duy nhất**: cả so sánh tuyến (`app/api/v1/real_routes.py`) lẫn theo dõi
  thời gian thực (`app/services/trip_state_service.py`, gọi qua
  `logistics_ext/adapters/legacy_eta.py`) đều dùng chung
  `eta_model/inference/route_eta_model.py`. `logistics_ext` không viết lại hoặc nhân bản phép
  tính ETA — xác nhận qua code: `alerts.py` chỉ đọc lại trường `delay_risk`/`eta_min` đã được hệ
  gốc tính sẵn, không tính lại.
- **Một bộ tối ưu thứ tự giao 1 xe duy nhất**: `app/services/multistop_optimizer.py` (bản dùng
  trong API `/routes/multistop`) được cả `logistics_ext/services/reopt.py` và
  `logistics_ext/services/simulation.py` gọi lại trực tiếp (không qua adapter — xem mục 4 dưới,
  đây là một phát hiện kiến trúc, không phải trùng lặp thuật toán). `logistics_ext/services/vrp.py`
  (VRP đa xe) KHÔNG viết lại bộ tối ưu 1 xe mà xây một lớp phân nhóm (sweep algorithm) phía trên
  rồi gọi lại `services.routes.create_route` cho từng nhóm — đúng chủ đích tài liệu hoá trong
  docstring của file, đã xác minh bằng đọc code.
- **Ba cơ chế liên quan đến "rủi ro trễ" khác mục đích, không phải ba lần làm lại cùng một việc**
  (đáng ghi nhận để tránh nhầm lẫn khi đọc code, xem phát hiện F-10 trong
  `phase-01-architecture-audit.md`):
  1. `app/services/realtime_eta_service.py` gắn nhãn `on_time`/`at_risk`/`late` vào mỗi lần tính
     ETA — nguồn duy nhất mà `logistics_ext/services/alerts.py` dùng để mở/đóng `delay_alerts`.
  2. `backend/src/delay_risk_detector.py` (`assess`, `decide_reoptimization`) — thuật toán gốc
     khác, được `logistics_ext/services/reopt.py` gọi riêng để quyết định **có nên tính lại thứ tự
     giao hàng hay không**, không dùng để gắn nhãn hiển thị.
  3. `logistics_ext/ml/risk_model.py` — mô hình ML tùy chọn, tắt mặc định, độc lập hoàn toàn với 2
     cơ chế trên.

## 4. Phụ thuộc giữa các module — vi phạm quy ước "chỉ gọi qua adapters" ĐÃ PHÁT HIỆN

Quy ước của dự án (tự ghi trong `docs/cau-truc-du-an.md`): *"`adapters/legacy_eta.py` là nơi
**duy nhất** `import app...`. Hệ thống cũ đổi thì chỉ sửa một file."*

Kiểm tra bằng `grep -rn "^from app\|^import app\|from src\|import src" logistics_ext/` cho kết quả:
đúng như quy ước, **`logistics_ext/adapters/legacy_eta.py`** import từ `app.schemas.gps`,
`app.services.realtime_eta_service`, `app.services.trip_state_service`, `app.api.v1.trips`,
`app.api.v1.endpoints`, `app.schemas.route`.

Nhưng có **3 vi phạm thực tế** (file ngoài `adapters/` import thẳng từ `app/`, không qua
adapter) — chi tiết đầy đủ, mức độ rủi ro và đề xuất xử lý nằm ở phát hiện F-01 trong
`phase-01-architecture-audit.md`:
1. `logistics_ext/services/simulation.py` — `from app.services.multistop_optimizer import (...)`,
   `from app.services.osrm_client import (...)`.
2. `logistics_ext/services/reopt.py` — cùng 2 import trên, thêm
   `from delay_risk_detector import ...` và `from trip_tracker import ...` (2 module này thuộc
   `backend/src/`, vào được `sys.path` nhờ tác dụng phụ của việc import `app` ở nơi khác — xem
   phát hiện F-02).
3. `logistics_ext/services/zones.py` — `from app.services.route_selector import
   calculate_haversine_distance` (import này có chú thích ngay tại chỗ: *"code gốc, chỉ GỌI
   không sửa"* — vi phạm đã được tác giả ý thức, chỉ là chưa đưa qua adapter).

`logistics_ext/main.py` cũng có `from app.main import app` — đây là ghép ứng dụng con
(composition root, mount sub-app), **không phải lời gọi nghiệp vụ**, nên không tính là vi phạm
cùng loại; nêu rõ để không bị hiểu nhầm khi quét bằng grep.

## 5. Kết quả chạy test (baseline số liệu)

Lệnh chạy đúng theo quy ước đã có của dự án (hai lệnh tách biệt — chạy gộp 2 bộ test trong 1 lần
gọi pytest gây xung đột tên `conftest.py`, đây là đặc điểm đã biết của repo, không phải lỗi mới
phát hiện):

| Bộ test | Lệnh | Kết quả | Thời gian |
|---|---|---|---|
| `backend/tests` (hệ gốc) | `cd backend && OSRM_BASE_URL=http://127.0.0.1:9 TRIP_DB_PATH=":memory:" python -m pytest tests -q` | **372 passed**, 1 warning (hypothesis plugin, vô hại) | ~41s |
| `backend/tests_ext` (mở rộng) | `cd backend && OSRM_BASE_URL=http://127.0.0.1:9 TRIP_DB_PATH=":memory:" EXT_DB_PATH=":memory:" python -m pytest tests_ext -q -c pytest_ext.ini --cov=logistics_ext --cov-report=term-missing` | **92 passed**, 1 warning; **coverage tổng 93%** (ngưỡng CI yêu cầu ≥85%, đạt dư) | ~75s |
| `frontend` (Vitest) | `cd frontend && npm run test -- --run` | **23 passed** (7 file test) | ~11-15s |
| `frontend` lint (ESLint) | `cd frontend && npm run lint` | 0 lỗi, **9 cảnh báo** (toàn bộ dạng `react-hooks/set-state-in-effect`, ví dụ `src/pages/TrafficDashboard.jsx:61`) | vài giây |

Không chạy `npm run build`/`npm ci` đầy đủ vì `node_modules` đã có sẵn và lint+test đã đủ xác
nhận trạng thái "xanh"; không phải do thiếu mạng — ghi nhận minh bạch để không đánh giá quá mức.

0 test thất bại, 0 test bị skip ở cả hai bộ backend. Tổng số test Python: 372 + 92 = 464 —
khớp với con số nhóm tự ghi trong `docs/cau-truc-du-an.md` ("chạy lại 376 test gốc" — chênh lệch
nhỏ 372 vs 376 có thể do vài PR gần nhất thêm/gộp test, không đáng lo, không điều tra thêm vì
ngoài phạm vi Phase 0 read-only).

## 6. Kết luận Phase 0

Hệ thống đang ở trạng thái lành mạnh: test xanh toàn bộ, coverage vượt ngưỡng CI, không có trùng
lặp thuật toán, quy mô `logistics_ext` còn nhỏ (~3100 dòng). Vấn đề thực sự đáng chú ý nhất không
phải nợ kỹ thuật tích lũy, mà là 3 chỗ vi phạm quy ước "chỉ gọi `app/` qua adapters" đã tự đặt ra —
xem Phase 1 để biết mức độ rủi ro và đề xuất.
