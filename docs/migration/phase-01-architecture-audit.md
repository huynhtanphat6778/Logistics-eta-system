# Phase 1 — Audit kiến trúc (đọc code thật, không sửa)

Phạm vi: `backend/logistics_ext/*`, có đối chiếu với `frontend/` và `app/`/`src/` chỉ ở mức ranh
giới gọi vào (không đánh giá chất lượng nội bộ của vùng bảo vệ — không trong phạm vi nhiệm vụ).

Mỗi phát hiện: vị trí · hiện trạng · vấn đề · tác động nghiệp vụ · tác động kỹ thuật · đề xuất ·
rủi ro di trú (Thấp/Trung bình/Cao) · công sức ước tính (S/M/L) · mức ưu tiên.

---

## F-01 — Vi phạm quy tắc "chỉ gọi `app/` qua `adapters/`" ở 3 file service

**Vị trí**: `logistics_ext/services/simulation.py` (dòng 40-42), `services/reopt.py` (dòng 38-41),
`services/zones.py` (dòng 13).

**Hiện trạng**: cả 3 file `import` trực tiếp từ `app.services.multistop_optimizer`,
`app.services.osrm_client`, `app.services.route_selector` thay vì gọi qua
`adapters/legacy_eta.py` như chính dự án đã quy định trong `docs/cau-truc-du-an.md`.

**Vấn đề**: phá vỡ bất biến "hệ thống cũ đổi giao diện thì chỉ sửa một file" — nếu
`multistop_optimizer.evaluate_order`/`matrices_from_osrm`/`replan` hay chữ ký của
`OsrmClient`/`OsrmConfig` thay đổi, phải sửa ở 3 nơi thay vì 1.

**Tác động nghiệp vụ**: thấp trong ngắn hạn (hệ gốc đã ổn định, 372 test xanh, ít khả năng đổi
API nội bộ đột ngột); tăng dần theo thời gian nếu `app/` được chỉnh sửa bởi người khác trong nhóm
mà không biết `logistics_ext` đang phụ thuộc trực tiếp vào các hàm này.

**Tác động kỹ thuật**: tăng diện bề mặt phải kiểm tra mỗi khi đổi `app/services/multistop_optimizer.py`
hoặc `osrm_client.py`; code review khó phát hiện "còn chỗ nào gọi trực tiếp" nếu không grep thủ công
(không có cơ chế tự động chặn, ví dụ lint rule hay test kiến trúc).

**Đề xuất**: chuyển các hàm `CostConfig, GeoStop, NoFeasibleOrderError, Stop, evaluate_order,
matrices_from_osrm, optimize, replan, OsrmClient, OsrmConfig, OsrmError,
calculate_haversine_distance` thành các hàm bọc (wrapper) trong `adapters/legacy_eta.py`, rồi đổi
3 file service sang gọi qua đó. **Đây là thay đổi chỉ chạm vào `logistics_ext/`, không chạm
`app/`/`src/`, nên không cần xin phép đặc biệt để thực hiện** (khác với việc sửa chính `app/`) —
tuy vậy vẫn nằm ngoài phạm vi Phase 0-2 (chỉ đọc), nên chỉ ghi nhận ở đây, chưa thực hiện.

**Rủi ro di trú**: Thấp (chỉ đổi nơi import, không đổi hành vi; có 92 test tích hợp qua HTTP sẽ bắt
được ngay nếu sai).
**Công sức**: S (vài giờ, 3 file).
**Ưu tiên**: **Trung bình** — đáng làm sớm vì rẻ và đúng ngay quy ước nhóm tự đặt ra, nhưng không
khẩn vì chưa gây lỗi thật nào.

---

## F-02 — Phụ thuộc ngầm vào tác dụng phụ `sys.path` của `app/__init__.py`

**Vị trí**: `logistics_ext/services/reopt.py` (dòng 40: `from delay_risk_detector import ...`,
dòng 41: `from trip_tracker import ...`); cơ chế gốc tại `backend/app/__init__.py`.

**Hiện trạng**: `app/__init__.py` khi được import sẽ tự thêm thư mục gốc repo và `backend/src/`
vào `sys.path`. `reopt.py` dựa vào việc `app` đã từng được import trước đó trong cùng tiến trình
(đúng trong mọi đường chạy hiện tại: ứng dụng thật qua `main.py` import `app.main` trước, test qua
fixture của `tests_ext/conftest.py`) để câu lệnh `import delay_risk_detector` (module nằm trong
`backend/src/`, không phải gói con của `app`) chạy được, dù bản thân `reopt.py` không tự khai báo
phụ thuộc này.

**Vấn đề**: một "hợp đồng ngầm" không được viết ra ở nơi dùng nó — ai đọc riêng `reopt.py` sẽ
không biết vì sao `import delay_risk_detector` hoạt động được.

**Tác động nghiệp vụ**: không ảnh hưởng hiện tại vì mọi đường chạy đều qua `main.py`.

**Tác động kỹ thuật**: dễ vỡ nếu có ai viết một script/test mới chỉ import
`logistics_ext.services.reopt` mà không qua `main.py`/`conftest.py` trước — sẽ gặp `ModuleNotFoundError`
khó hiểu vì lỗi không nằm ở chính file đang chạy.

**Đề xuất**: không cần sửa `app/__init__.py` (vùng bảo vệ). Trong `logistics_ext`, có thể thêm một
dòng chú thích tại đầu `reopt.py` giải thích rõ phụ thuộc này (đã có một phần chú thích tương tự ở
`core/config.py` dòng 10), hoặc (tốt hơn) coi đây là lý do bổ sung để gộp 2 import này vào
`adapters/legacy_eta.py` cùng lúc với F-01.

**Rủi ro di trú**: Thấp. **Công sức**: S (gộp chung với F-01). **Ưu tiên**: Thấp (chỉ là rủi ro
tiềm ẩn, chưa từng gây lỗi thật — 92/92 test qua).

---

## F-03 — SQL trực tiếp trong router `api/auth.py` (vi phạm nhẹ quy tắc "api/ không viết SQL")

**Vị trí**: `logistics_ext/api/auth.py` — `list_users` (dòng ~45), `list_customers` (~50),
`list_shippers` (~57).

**Hiện trạng**: 3 endpoint chạy `db.all("SELECT ...")` trực tiếp trong hàm router thay vì gọi một
hàm trong `services/accounts.py`.

**Vấn đề**: vi phạm quy ước đã tự đặt "`api/` ... không viết SQL". Mức độ nhẹ: đều là truy vấn
`SELECT` đơn giản, không có logic nghiệp vụ, không rủi ro tiêm SQL (dùng tham số hoá chuẩn qua
`db.all`, không nối chuỗi dữ liệu người dùng — chỉ `list_shippers` nối chuỗi `WHERE` nhưng giá trị
đến từ hằng số cố định `"WHERE u.is_active = 1"` hoặc rỗng, không từ input người dùng, nên **không
có rủi ro tiêm SQL thực tế**).

**Tác động nghiệp vụ**: không có — hành vi đúng, test đã phủ qua test tích hợp.

**Tác động kỹ thuật**: không nhất quán tầng, tăng chi phí bảo trì nhẹ (lần sau ai đó cần thêm điều
kiện lọc sẽ phải sửa router thay vì service).

**Đề xuất**: chuyển 3 truy vấn trên thành hàm trong `services/accounts.py` (ví dụ
`accounts.list_all_users(db)`, `accounts.list_customers(db)`,
`accounts.list_shippers(db, include_locked)`).

**Rủi ro di trú**: Thấp. **Công sức**: S. **Ưu tiên**: Thấp.

---

## F-04 — Race condition đã tự ghi nhận trong `core/queue.py` (enqueue trước khi transaction commit)

**Vị trí**: `logistics_ext/core/queue.py`, docstring đầu file (dòng 11-15).

**Hiện trạng**: nhóm đã tự phát hiện và ghi chú rõ: job được đẩy vào hàng đợi ngay khi gọi
`enqueue()`, kể cả khi đang ở trong một `db.tx()` chưa commit. Nếu giao dịch đó rollback sau đó,
job đã enqueue vẫn chạy nhưng không còn dữ liệu để cập nhật.

**Vấn đề**: đây KHÔNG phải phát hiện mới của audit này — ghi nhận lại ở đây để đưa vào hồ sơ migration
chính thức, đúng yêu cầu rà soát toàn diện.

**Tác động nghiệp vụ**: thấp — hậu quả là "một job vô ích" (ví dụ gửi thông báo cho một đơn hàng
mà việc tạo đơn đó đã bị rollback), không làm sai dữ liệu đã lưu, không crash.

**Tác động kỹ thuật**: job chạy trên dữ liệu không tồn tại — nếu hàm xử lý job không tự kiểm tra
"record còn tồn tại không" trước khi dùng, có thể ném exception (đã được `_run()` bắt và log, không
làm chết worker thread — xem `core/queue.py` khối `try/except Exception: logger.exception(...)`).

**Đề xuất** (đã được chính nhóm gợi ý sẵn trong docstring): chỉ `enqueue()` sau khi `db.tx()` commit
thành công — có thể làm bằng cách thu thập các job trong một danh sách cục bộ trong lúc ở trong
`tx()`, rồi gọi `enqueue()` cho từng job ngay sau khi khối `with db.tx():` kết thúc thành công
(không raise).

**Rủi ro di trú**: Trung bình — đụng tới mọi nơi gọi `enqueue()` bên trong `tx()` (cần rà soát hết,
không chỉ sửa 1 chỗ).
**Công sức**: M.
**Ưu tiên**: **Trung bình** — là lỗi thật (dù hậu quả nhẹ) ở một quy mô thực tế sẽ tăng dần theo
lưu lượng, nhưng ở quy mô đồ án hiện tại (SQLite 1 tiến trình, lưu lượng thấp) không cấp bách.

---

## F-05 — `EXT_SECRET` không có giá trị mặc định cố định — đúng về bảo mật, cần lưu ý vận hành

**Vị trí**: `logistics_ext/core/security.py` dòng 16-18.

**Hiện trạng**: nếu không đặt biến môi trường `EXT_SECRET`, khóa ký token (HMAC-SHA256) được sinh
ngẫu nhiên mỗi lần tiến trình khởi động (`secrets.token_hex(32)`).

**Vấn đề**: đây là **thực hành đúng** (không hardcode secret mặc định, một lỗi bảo mật phổ biến) —
liệt kê ở đây không phải như một lỗi mà như một điểm cần ghi vào tài liệu vận hành: nếu
`EXT_SECRET` không được đặt trong môi trường production/demo thật, mọi token cũ sẽ mất hiệu lực
mỗi lần restart (người dùng bị đăng xuất hàng loạt).

**Tác động nghiệp vụ**: không ảnh hưởng ở môi trường test/CI (mỗi lần chạy test là một tiến trình
mới, không cần token sống sót qua restart). Ảnh hưởng nếu triển khai demo chạy dài: cần đặt
`EXT_SECRET` cố định trong `.env` khi deploy thật.

**Đề xuất**: không cần sửa code. Ghi rõ trong tài liệu vận hành (`backend/logistics_ext/README.md`
hoặc hướng dẫn chạy) rằng `EXT_SECRET` nên được đặt cố định ngoài môi trường phát triển.

**Rủi ro di trú**: không áp dụng (không phải thay đổi code). **Công sức**: S (chỉ thêm 1 dòng tài
liệu). **Ưu tiên**: Thấp — nhưng **nên làm khi có dịp**, vì là chi phí gần như bằng 0.

---

## F-06 — `logistics_ext/main.py` có coverage thấp nhất trong toàn gói (73%)

**Vị trí**: `logistics_ext/main.py`, đo bằng `pytest --cov=logistics_ext --cov-report=term-missing`
(dòng thiếu: 33-37, 47-51, 69-72).

**Hiện trạng**: đây là điểm khởi chạy (mount static files, xử lý lỗi toàn cục qua exception
handler, logic bootstrap tài khoản demo/admin đầu tiên qua biến môi trường
`EXT_BOOTSTRAP_DEMO`/`EXT_ADMIN_USER`). Các nhánh thiếu coverage nhiều khả năng là đường bootstrap
tài khoản (chỉ chạy khi biến môi trường được đặt, điều mà bộ test có chủ đích không bật để tránh
side-effect) và một phần xử lý lỗi toàn cục.

**Vấn đề**: đây là coverage thấp nhất trong toàn bộ gói nhưng **không vi phạm ngưỡng CI** (CI yêu
cầu tổng `--cov-fail-under=85`, toàn gói đang ở 93%) — nêu ra để nhóm biết đây là điểm mù cụ thể,
không phải để báo động.

**Tác động nghiệp vụ**: thấp — logic bootstrap tài khoản chỉ chạy một lần khi khởi động lần đầu,
lỗi ở đây (nếu có) sẽ lộ ra ngay khi chạy thử thủ công, không âm thầm.

**Đề xuất**: nếu muốn nâng coverage module này, thêm 1-2 test gọi thẳng hàm bootstrap với biến môi
trường giả lập thay vì qua toàn bộ vòng đời ứng dụng.

**Rủi ro di trú**: không áp dụng (chỉ là đề xuất thêm test, không sửa code sản phẩm).
**Công sức**: S. **Ưu tiên**: Thấp.

---

## F-07 — Model ETA và các cơ chế "rủi ro trễ" không hợp nhất — rõ ràng về thiết kế, nhưng rủi ro về khả năng đọc hiểu cho người mới

**Vị trí**: `app/services/realtime_eta_service.py` (nhãn `delay_risk` gốc) ↔
`backend/src/delay_risk_detector.py` (`assess`/`decide_reoptimization`, dùng trong
`services/reopt.py`) ↔ `logistics_ext/ml/risk_model.py` (mô hình ML tùy chọn, tắt mặc định).

**Hiện trạng**: đã xác minh bằng đọc code (xem `phase-00-baseline.md` mục 3) — đây là 3 cơ chế có
mục đích khác nhau thật sự, không phải viết lại trùng lặp. Không phải một "lỗi" kiến trúc.

**Vấn đề**: dù không trùng lặp, việc có 3 khái niệm cùng tên miền "rủi ro trễ"/"delay risk" trong 3
file khác nhau, không có một tài liệu tổng hợp nào giải thích rõ ranh giới giữa chúng, tạo rủi ro
nhầm lẫn cho người đọc code mới (kể cả người chấm đồ án).

**Đề xuất**: bổ sung một đoạn ngắn (5-10 dòng) vào `docs/extension.md` hoặc
`docs/architecture.md` hiện có, liệt kê rõ 3 cơ chế và mục đích của từng cái — **đây là việc ghi
tài liệu, không phải việc sửa code**, có thể làm ngay không cần chờ phê duyệt Phase 3.

**Rủi ro di trú**: không áp dụng. **Công sức**: S. **Ưu tiên**: Thấp — chất lượng-cuộc-sống, không
khẩn.

---

## F-08 — Coverage test tổng thể vượt ngưỡng CI, không có service nào thiếu test hoàn toàn

**Vị trí**: toàn bộ `logistics_ext/services/*.py`.

**Hiện trạng**: đo bằng coverage thật (không suy đoán qua tên file) — **mọi file `services/*.py`
đều có coverage ≥84%** (thấp nhất là `simulation.py` ở 84%, cao nhất nhiều file đạt 100%). Lưu ý
phương pháp: `tests_ext/` là test tích hợp qua HTTP client (`client.post(...)`), không phải test
đơn vị import trực tiếp từng service — nên không thể suy ra "service nào không có test" chỉ bằng
cách grep tên module trong file test (ví dụ `vrp.py` không hề xuất hiện chữ "vrp" trong
`test_vrp.py` vì test gọi qua endpoint `/routes/multi-vehicle`, nhưng vẫn có 3 test chuyên biệt và
88% coverage dòng lệnh).

**Vấn đề**: không có vấn đề thực chất — phát hiện này được giữ lại trong audit để ghi nhận rằng
**đã kiểm tra, không có khoảng trống coverage đáng lo**, tránh việc Phase 3 sau này lãng phí công
sức "bổ sung test" cho những chỗ thực ra đã được phủ tốt.

**Đề xuất**: không cần hành động. Nếu muốn siết chặt hơn nữa, có thể bật
`--cov-report=term-missing` thường trực trong `ci-ext.yml` (hiện tại `--cov-fail-under=85` không in
chi tiết dòng thiếu) để dễ theo dõi xu hướng theo thời gian — là một cải tiến quy trình CI nhỏ,
không bắt buộc.

**Rủi ro di trú**: không áp dụng. **Công sức**: S (sửa 1 dòng YAML). **Ưu tiên**: Thấp.

---

## F-09 — Yêu cầu sửa `app/`/`src/` (nếu từng phát sinh) PHẢI qua phê duyệt rõ ràng của người dùng

Không có phát hiện nào trong Phase 1 này đề xuất sửa trực tiếp `app/`, `src/`, `eta_model/`,
`data/`, `gps_data/` hay `frontend/`. Ghi lại thành mục riêng để tuân thủ yêu cầu của nhiệm vụ: nếu
Phase 3 trở về sau phát sinh nhu cầu thực sự phải sửa các vùng này (ví dụ: đổi chữ ký hàm trong
`app/services/multistop_optimizer.py` để adapter gọi gọn hơn), việc đó **cần xin phê duyệt riêng,
rõ ràng bằng lời của người dùng cho từng thay đổi cụ thể**, không được suy luận ngầm từ việc phê
duyệt kế hoạch tổng thể.

---

## Bảng tổng hợp mức ưu tiên

| # | Phát hiện | Ưu tiên | Rủi ro di trú | Công sức |
|---|---|---|---|---|
| F-01 | 3 service import thẳng `app/` thay vì qua adapter | Trung bình | Thấp | S |
| F-02 | Phụ thuộc ngầm `sys.path` trong `reopt.py` | Thấp | Thấp | S (gộp F-01) |
| F-03 | SQL trực tiếp trong `api/auth.py` (3 endpoint) | Thấp | Thấp | S |
| F-04 | Race condition enqueue-trước-commit (`core/queue.py`) | Trung bình | Trung bình | M |
| F-05 | `EXT_SECRET` cần đặt cố định khi deploy thật | Thấp | — | S (tài liệu) |
| F-06 | Coverage thấp nhất ở `main.py` (73%, không vi phạm CI) | Thấp | — | S |
| F-07 | 3 cơ chế "rủi ro trễ" cần tài liệu hoá rõ ranh giới | Thấp | — | S (tài liệu) |
| F-08 | Không có khoảng trống coverage thật sự | — (xác nhận tốt) | — | — |

**Không có phát hiện mức Critical hoặc High.** Đây là một hệ thống đồ án nhỏ, được viết có kỷ luật
(transaction, parameterized SQL, rate limit, idempotency, audit log, error handling nhất quán),
vi phạm kiến trúc duy nhất đáng kể (F-01) đã được tự nhận biết một phần (chú thích "chỉ GỌI không
sửa" ngay tại `zones.py`) và sửa rẻ, rủi ro thấp.
