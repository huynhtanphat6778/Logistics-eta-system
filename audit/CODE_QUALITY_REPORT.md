# Báo cáo chất lượng mã (mục A) — Lần #1, 18/12/2026

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Phạm vi: `backend/app`, `backend/src`, `backend/logistics_ext`, `eta_model`, `osm`, `scripts`, `frontend/src` (cả `data/`, `gps_data/` khi trùng lặp). Chỉ đọc mã + `git grep`/`wc`/script đọc file; không sửa gì. Chi tiết từng vấn đề ở `ISSUES.md` (báo cáo chỉ dẫn mã). Số liệu nền (kích thước, coverage, ESLint) lấy từ `evidence/2026-12-18.md`.

## Tóm tắt
| Nhóm | Kết luận | Mã |
|---|---|---|
| Bảo mật — xác thực | `/ext/api` đạt; `/api/v1` ghi dữ liệu không cần đăng nhập | AUD-006 |
| Bảo mật — khác | SQL, mật khẩu, khóa ký, XSS: đạt. Còn vài điểm nhỏ | AUD-013 |
| Trùng lặp | route_selector 2 bản; haversine x9; escapeHtml x3; DP x2 | AUD-007, 008, 009 |
| Nuốt lỗi | Mã `logistics_ext` sạch; `eta_model/`, `app/`, `osm/`, frontend còn chỗ im lặng | AUD-010 |
| Code chết | 1 module + 1 model + 1 route stub + vài hàm chỉ test dùng | AUD-011 |
| Bảo trì | 5 trang React 488–819 dòng; 3 file Python > 500; 17 hàm ≥ 80 dòng | AUD-012 |

Không có vấn đề CRITICAL. 1 HIGH (AUD-006), 3 MEDIUM (007, 010, 012), 4 LOW.

## 1. Bảo mật

### 1.1 Xác thực trên từng router — AUD-006
- `/ext/api` (12 file router, 59 route gồm WebSocket): kiểm bằng script đọc chữ ký hàm của mọi `@router.*` trong `logistics_ext/api/*.py`; mọi route có `require(...)` hoặc `current_user`, **trừ 4 route cố ý công khai**: `/auth/register`, `/auth/login` (có rate limit, `auth.py:33`), `/health`, WebSocket `/ws/trips/{id}` (`realtime.py:21`, docstring nói rõ). Vai trò lấy từ DB mỗi request (`deps.py:25-27`) nên khóa tài khoản có hiệu lực ngay.
- `/api/v1` (5 router của `app/`): **không có xác thực**, chỉ `DELETE /trips/{id}` dùng `X-API-Key` (`trips.py:188-201`). Các route ghi: `POST /gps/ingest`, `POST /trips`, `POST /trips/{id}/reset`, cộng route gọi OSRM/ML tốn tài nguyên. Rate limit (`gps_limiter`, `login_limiter`) chỉ áp ở `/ext/api`. Hai app chạy chung cổng 8000 đã publish (`docker-compose.yml:19-20`). Đây là vấn đề HIGH duy nhất; chi tiết, ảnh hưởng, đề xuất ở AUD-006. Không phải mục "đã biết" — `docs/migration/phase-01-architecture-audit.md` không nêu (F-01..F-09 xét kiến trúc, F-05 chỉ xét `EXT_SECRET`).

### 1.2 Những điều đã kiểm và đạt
| Mục | Bằng chứng |
|---|---|
| SQL ghép chuỗi | Tìm `f"SELECT|INSERT|UPDATE|DELETE`, `.format`, nối `+` trong `app/`, `src/`, `logistics_ext/`: 6 chỗ dùng f-string, nhưng phần chèn vào chỉ là mệnh đề cố định kèm `?` (`audit_service.py:41-44`, `exceptions_service.py:118-120`) hoặc dãy `?,?,?` (`routes_service.py:35`, `vrp_service.py:54`, `shipper_profile_service.py:107`). Giá trị người dùng luôn qua tham số. Không thấy SQL injection. |
| Mật khẩu | PBKDF2-SHA256 200.000 vòng, muối ngẫu nhiên 16 byte, so sánh `hmac.compare_digest` (`security.py:12,22-34`); mật khẩu 8–128 ký tự (`schemas/auth.py:10`). |
| Khóa ký token | Không có khóa mặc định cố định: không đặt `EXT_SECRET` thì sinh ngẫu nhiên mỗi lần chạy (`security.py:18`); `start.ps1:92`/`start.sh:80` tự sinh. Đã biết: F-05. |
| Bí mật trong repo | `git ls-files` chỉ có `backend/.env.example`, `frontend/.env.example`; không thấy `.env`/`.pem`/`.key`. Mật khẩu admin/staff không có mặc định (`main.py:29-52`). Ngoại lệ nhỏ: `scripts/e2e_map/run_all.sh:12` có mật khẩu test `Matkhau#2026` (script kiểm thử cục bộ). |
| XSS ở HTML dựng bằng chuỗi | Popup bản đồ React: mọi giá trị người dùng qua `escapeHtml` (`DeliveryPopup.js:52-65`, `FleetVehicleMarkers.js:27-50`, `DeliveryMarkers.js:72`). UI tĩnh `web/`: mọi chuỗi từ server qua `esc()` (`common.js:22`); phần không escape là số/enum do server kiểm (`a.level`, `a.eta_min`, `s.seq`). Không dùng `dangerouslySetInnerHTML`. Ngoại lệ: `lastTimestamp` ở `DriverMarker.js:27-30` — không khai thác được vì `fromisoformat` chặn ký tự lạ (AUD-013). |
| CORS | Danh sách cố định 4 origin localhost, `allow_credentials=False` (`app/main.py:68-81`); không dùng `*` kèm thông tin xác thực. Chỉ bất tiện khi triển khai origin khác (AUD-013). |

### 1.3 Điểm nhỏ — AUD-013
Token React ở `localStorage` (`api.js:10-18`); tài khoản demo cứng + nút "Vào nhanh" luôn hiện (`AuthPage.jsx:29-30`); CORS không đọc env; `/ext/api/health` công khai trả lỗi DB thô (`health.py:25`); geocode công khai dùng chung hạn mức 1 request/giây.

## 2. Trùng lặp

| Mã | Nội dung | Mức |
|---|---|---|
| AUD-007 | `app/services/route_selector.py` (320 dòng) và `src/route_selector.py` (289 dòng) là hai bản độc lập; runtime chỉ dùng bản `src` cho chọn tuyến, bản `app` chỉ được lấy `calculate_haversine_distance`; phần chọn tuyến của bản `app` chỉ test chạm tới. Trùng 7 tên; `NoValidRouteError` khác lớp cha. | MEDIUM |
| AUD-008 | Haversine ở 9 nơi, 3 giá trị bán kính (6371 / 6371.0088 / 6371000) và 3 kiểu tham số. | LOW |
| AUD-009 | `escapeHtml` x2 trong React + `esc` ở UI tĩnh; Douglas–Peucker Python + JS (ghi chú `docs/extension.md:125` nói cố ý); `_row_or_404` x3. | LOW |

Hai bản `multistop_optimizer`/`osrm_client` ở `app/services` là shim 3 dòng (evidence §3.2) — không tính là trùng. Việc `app/__init__.py` sửa `sys.path` đã biết: F-02.

## 3. Xử lý ngoại lệ — AUD-010
Cách đo: script duyệt mọi `except` trong mã không-test (Python), phân loại "rộng + im lặng" (`pass`/`return None`/`return []`…) và "rộng không log/raise".
- `logistics_ext/` (11 file có `except Exception`): mọi chỗ đều `logger.exception`/`warning` hoặc `raise`. Không có `except: pass`. Không có `except:` trần ở toàn repo.
- Im lặng đáng chú ý:
  - `eta_model/inference/route_eta_model.py:110,126` trả `None`; **`:161` trả `out_of_domain: False` khi gặp lỗi bất kỳ** — hiểu thành "an toàn".
  - `app/api/v1/endpoints.py:122`: lỗi khi dựng hình học tuyến → `route_geo = None`, không log.
  - `osm/routing/candidate_routes.py:61`: OSRM lỗi → `[]`.
  - Frontend: `.catch(() => {})` ở `HomeDashboardPage.jsx:278,281,284` và `main.jsx:264,561` (KPI trang chủ rỗng, không báo).
- Chấp nhận được: các `print` + trả lỗi ở script/ví dụ (`predict_eta.py`, `osm/examples`, `train_route_eta_model.py`), `security.py` (token sai → `None`/`False`).

## 4. Code chết — AUD-011
Cách đo: đếm tham chiếu tên hàm/module trong mã không-test bằng script + `git grep`; đối chiếu evidence §4.2 cho route không có client.
- Module không ai import: `eta_model/inference/predict_eta.py` (và `models/rf_model_pipeline.joblib` chỉ nó dùng). `reopt_experiment.py` chỉ test dùng (công cụ thử nghiệm).
- Route stub: `POST /gps/track` (`endpoints.py:302`, `deprecated=True`, chỉ phản hồi lại tham số).
- Hàm chỉ test gọi: `worst_alert`, `count_by_status`, `format_replan_report`, `reset_db`.
- Frontend: `components/ui/tabs.jsx` không ai import; export không dùng `refreshCurrentUser`, `RECOMMENDED_COLOR`.
- **Không phải mã chết:** các route `/ext/api` không có client React (đơn, tuyến, sự cố, reopt…) — có UI tĩnh gọi hoặc là API chưa nối UI (evidence §4.2); thuộc báo cáo chức năng, không xếp vào đây.

## 5. Khả năng bảo trì — AUD-012
| Loại | Số liệu (đo bằng `wc -l`, AST) |
|---|---|
| File > 500 dòng (không test) | 5 JSX (819, 815, 789, 754, 554) + `MultiStopPage.jsx` 535; Python: `prepare_trips_data.py` 732, `multistop_optimizer.py` 693, `gps_simulator.py` 549 |
| Component React lớn nhất | `LiveTrackingPage` ~731 dòng, `RouteComparePage` ~631, `App()` ~598 (`main.jsx:193`), `AuthPage` ~524, `HomeDashboardPage` ~488 |
| Hàm Python ≥ 80 dòng | 17 hàm; dài nhất `scripts/eval_delay_warning.py:65` 183, `calculate_realtime_eta_and_risk` 157, `plan_multistop_route` 133 |
| `logistics_ext` | không file > 500 dòng; hàm dài nhất 105 dòng — gọn hơn phần còn lại |
| Test cho trang lớn | không có cho `AuthPage`, `HomeDashboardPage`, `LiveTrackingPage`, `RouteComparePage`, `MultiStopPage` (evidence §2.3) |

Số `noqa` ít (12 file, đa số có lý do nêu kèm), không `TODO/FIXME/HACK` trong mã không-test.

## 6. Chưa kiểm
- Không gửi thật request tới `/api/v1` để chứng minh AUD-006 (chỉ đọc mã); không thử chèn HTML qua `lastTimestamp`.
- Chưa so hành vi từng ca giữa hai `route_selector` (AUD-007).
- Độ dài hàm JS là ước tính theo khai báo kế tiếp, không dùng parser.
- Chưa quét phụ thuộc có lỗ hổng (không có công cụ được phép), chưa kiểm `requirements*.txt`.
