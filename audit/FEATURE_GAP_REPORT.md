# Báo cáo chức năng thiếu (mục D) — Lần #1, 18/12/2026

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Mục tiêu đề tài: **dự báo thời gian giao và cảnh báo nguy cơ trễ cho điều phối viên** (giao hàng đô thị TP.HCM). Cách làm: dựa trên `BUSINESS_LOGIC_REVIEW.md` (luồng + `file:dòng` không lặp lại ở đây), `evidence/2026-12-18.md` §4 (bản đồ endpoint) và §5 (dữ liệu mô phỏng); bổ sung kiểm trực tiếp bằng `grep`/đọc mã ở **cả hai giao diện** (React `frontend/src` và UI tĩnh `backend/logistics_ext/web/*.js`) và cả hai backend (`app/`+`src/`, `logistics_ext/`). Không chạy gì ghi vào repo. Chi tiết vấn đề mới ở `ISSUES.md` (AUD-029..034).

**Quy tắc xếp bậc (chốt theo phán quyết của controller):**
(a) Nghiệp vụ có vấn đề HIGH còn mở, hoặc một hạng mục P1 (mức ưu tiên hành động ở §3) thuộc **lõi**, thì tối đa chỉ được xếp "Chưa hoàn thiện". Đây là điều kiện ĐỦ để hạ bậc, không phải điều kiện duy nhất; mọi lý do hạ bậc khác phải ghi rõ trong ô.
(b) "Chỉ có giao diện" được ưu tiên hơn "Chưa hoàn thiện" khi đầu ra người dùng nhìn thấy không dựa trên logic/dữ liệu thật.
(c) "P1" là mức ưu tiên hành động ở §3 (P1/P2/P3), khác với mức nghiêm trọng của vấn đề (CRITICAL/HIGH/MEDIUM/LOW).
**"Lõi"** = phần trực tiếp tạo ra mục tiêu đề tài: dự báo thời gian giao (ETA), cảnh báo nguy cơ trễ cho điều phối viên, và các bước điều phối/giao hàng mà cảnh báo đó dẫn tới (tạo tuyến, theo dõi, giao, xử lý sự cố). Chức năng phụ (báo cáo, lịch bảo trì, giao diện trang trí) không thuộc lõi.

**Thang đánh giá:** Hoàn thiện = có logic thật + (khi cần) giao diện + test, dùng được cho điều phối; Chưa hoàn thiện = có nhưng thiếu mảnh quan trọng; Chỉ có giao diện = màn hình có nhưng số liệu giả/tĩnh/mô phỏng hiển thị như thật; Thiếu = không có. Mọi con số ETA/GPS đo trên dữ liệu **mô phỏng** (evidence §5.1).

## 1. Bảng 11 nghiệp vụ

| # | Nghiệp vụ | Trạng thái | Bằng chứng (có / thiếu) | Vấn đề |
|---|---|---|---|---|
| 1 | Transportation Management | **Chưa hoàn thiện** | Có: tạo/bắt đầu/hoàn tất tuyến (`api/routes.py:19`, `routes_service.py:93,243`), UI tĩnh `staff.js` giao việc; React không có trang tuyến/giao việc (evidence §4.2). Thiếu: đổi/hủy/gán lại tuyến đang chạy (AUD-021); không gợi ý shipper phù hợp (grep `suggest_shipper|recommend` trong `logistics_ext` rỗng); nhân viên giao việc chỉ qua UI tĩnh | AUD-021, 027 |
| 2 | Fleet Management | **Hoàn thiện** (phạm vi CRUD) | Có: xe/vùng cấm/shipper đủ API + 5 trang React có test (evidence §2.3, §4.1: `vehiclesApi`, `zonesApi`, `shipperManagementApi`). Chưa có: lịch bảo trì, báo cáo sử dụng xe (grep `odometer|next_service|maint_due` rỗng) — ngoài trọng tâm đề tài; ràng buộc tải/vùng cấm bị bỏ qua khi thiếu dữ liệu. **Lý do không hạ bậc:** AUD-025 mức MEDIUM, ưu tiên P2 (không phải HIGH/P1) và nằm ở rìa lõi (Fleet chỉ cấp dữ liệu cho tạo tuyến), nên không rơi vào điều kiện (a) | AUD-025 |
| 3 | Multi-stop Logistics | **Chưa hoàn thiện** (lý do hạ bậc: AUD-024 MEDIUM/P2-3, không thuộc điều kiện (a); tuyến > 5 điểm không được tối ưu — là lõi của multi-stop) | Có: tối ưu ≤ 5 điểm (vét cạn), dự phòng Haversine, đa xe `vrp_service.py` + 2 trang React (`MultiStopPage`, `MultiVehicleRoutingPage`). Thiếu: > 5 điểm không tối ưu, báo "thành công" im lặng; không có cửa sổ giờ nhận (chỉ hạn chót) | AUD-024 |
| 4 | Route Optimization | **Chưa hoàn thiện** | Có: tính lại khi có GPS/xe hỏng/đơn mới, đề xuất lưu `reopt_suggestions` + thông báo "Có đề xuất tính lại". Thiếu: **không giao diện nào duyệt/từ chối đề xuất** — grep `reopt` trong `frontend/src` và `logistics_ext/web/*.js` rỗng (kiểm lại hôm nay); > 5 điểm không bao giờ tính lại | AUD-033, 024 |
| 5 | ETA Prediction | **Chưa hoàn thiện** | Có: ETA từng điểm + độ tin cậy + khoảng + giải thích (`realtime_eta_service.py:213`), 403 test backend. Lõi dự báo ETA tốt, nhưng cảnh báo trễ (đầu ra chính) chỉ xét điểm kế tiếp (AUD-023, P1-3) nên hạ bậc. Ngoài ra: đo trên nhãn bản đồ/mô phỏng; mô hình rủi ro phân vị **tắt mặc định** (`EXT_RISK_MODEL`, `ml/risk_model/data.py:17`; `docker-compose.yml:21-28` không đặt; file `.joblib` không theo dõi git); không có đối chiếu ETA dự báo vs giờ giao thực | AUD-034, 023, 001, 010 |
| 6 | GPS Tracking | **Chưa hoàn thiện** | Có: API nhận GPS có lọc nhiễu/idempotency (`api/routes.py:57`, `trip_state_service.py:103-128`). Thiếu: **không có client gửi GPS thật** — grep `geolocation` trong `frontend/src` và `logistics_ext/web` rỗng; nguồn duy nhất là phát lại mô phỏng — **có gắn nhãn mô phỏng**: nút "Mô phỏng chạy theo đường dự kiến" (`shipper.js:15`), thông báo "Bắt đầu mô phỏng" (`shipper.js:35`), huy hiệu "Mô phỏng" và "[Mô phỏng]" (`LiveTrackingPage.jsx:676,229,718`); API replay trả `simulated: true` (`trips.py:119`) — (`shipper.js:15,32-48`, `LiveTrackingPage.jsx:207-237`) hoặc nhập tay (`LiveTrackingPage.jsx:240-262`); không phát hiện mất tín hiệu ở backend; "ngang qua = đã giao" | AUD-030, 022, 028, 006 |
| 7 | Traffic Integration | **Chỉ có giao diện** | Trang `TrafficDashboard` + `/traffic/summary` đọc CSV 100% mô phỏng (2.964/2.964 dòng), không nhãn; không gọi giao thông trực tiếp lúc chạy (grep `tomtom` trong `app`, `logistics_ext` rỗng); ETA chỉ dùng hệ số theo giờ + phạt 4 phút khi < 10 km/h. Trang chủ còn nhân số liệu này với hệ số bịa (xem #11) | AUD-026, 029 |
| 8 | Order Management | **Chưa hoàn thiện** | Có: tạo/sửa/xác nhận/hủy, máy trạng thái chặt, idempotency, kiểm toạ độ (`orders_service.py`, `lifecycle.py:15-21`); khách tạo đơn ở UI tĩnh `customer.js:28`, React chỉ `GET /orders`. Thiếu: đường lui `IN_DELIVERY` (AUD-021); `FAILED` là cụt (AUD-032); khách không thấy ETA (AUD-031) | AUD-021, 031, 032 |
| 9 | Delivery Management | **Chưa hoàn thiện** | Có: bắt đầu, báo thất bại, tự hoàn tất tuyến (`routes_service.py:243,265`). Thiếu: xác nhận giao do shipper (giao tự động theo vị trí, AUD-022); không bằng chứng giao (ảnh/chữ ký — grep `photo|signature|proof` ở `logistics_ext` chỉ khớp `audit_service.py`, không liên quan); lý do thất bại là chuỗi tự do; không giao lại/hoàn kho | AUD-022, 032 |
| 10 | Exception Management | **Chưa hoàn thiện** | Có: 7 loại sự cố, xe hỏng → `MAINTENANCE` + tính lại ép buộc (`exceptions_service.py:27,49-92`), audit-log, test. Thiếu: **không giao diện** (`/exceptions*`, `/audit-log` không client nào gọi, evidence §4.2; `web/*.js` rỗng khi grep); không nối vào trạng thái đơn/tuyến; mất GPS chỉ do người báo | AUD-033, 028, 021 |
| 11 | Real-time Monitoring | **Chưa hoàn thiện** | Có: `/monitor` poll 12 s + bản đồ đội xe với ETA/rủi ro từng điểm (`HomeDashboardPage.jsx:272-380`, `FleetVehicleMarkers.js:25`), WS trạng thái chuyến, danh sách cảnh báo ở UI tĩnh (`staff.js:11-14`). **Phần "Chỉ có giao diện":** bộ lọc Hôm nay/7 ngày/30 ngày ở trang chủ không lọc dữ liệu, chỉ nhân tốc độ với 1,0/0,96/0,92 (`HomeDashboardPage.jsx:48-52,307-333`), có số dự phòng cứng 24,5/21,2/27,8 km/h, "18 đoạn" (`:313,329,476`); khách/shipper thấy bản đồ "minh hoạ" 4 điểm cứng (`:360-380`). Thiếu: KPI đúng giờ/thất bại, danh sách cảnh báo trễ trong React, cờ mất GPS. **Lý do vẫn "Chưa hoàn thiện" (không hạ xuống "Chỉ có giao diện" theo quy tắc (b)):** phần cốt lõi của màn này — `/monitor` + vị trí/ETA/rủi ro trễ từng điểm lấy từ backend — là logic và dữ liệu thật; phần giả (bộ lọc ngày, số dự phòng, 4 điểm minh hoạ) chỉ là phụ trợ, đã tính vào AUD-029 và P1-1 | AUD-029, 034, 016, 023 |

Tổng: Hoàn thiện 1 (Fleet: không dính HIGH/P1; AUD-025 là MEDIUM) · Chưa hoàn thiện 9 · Chỉ có giao diện 1 (Traffic, P1-1; trang chủ có phần giả ở mục 11) · Thiếu 0 (không nghiệp vụ nào thiếu hoàn toàn; thiếu từng chức năng con — xem §2).

## 2. Chức năng con còn thiếu — đã kiểm "không có ở nơi khác"

| Chức năng | Kiểm ở đâu | Kết quả |
|---|---|---|
| Duyệt/từ chối đề xuất tính lại | `frontend/src`, `logistics_ext/web/*.js`, `app/` | không có UI; API có (`/routes/{id}/reopt-suggestions*`) |
| Xem/ghi sự cố, nhật ký hành động, lịch sử ETA | như trên | không có UI; API có |
| Cảnh báo trễ cho khách | `alerts_service.py:44` chỉ `notify_staff`; `orders_service.py:62-77` không trả ETA; `customer.js` không có ETA | thiếu |
| GPS từ thiết bị thật | `geolocation` toàn repo (không tính test) | thiếu |
| Giao lại / hoàn kho đơn `FAILED` | `lifecycle.py:15-21` (`FAILED: set()`), grep `redeliver|reschedule` rỗng | thiếu |
| Bằng chứng giao hàng | grep `photo|signature|proof` | thiếu |
| Cửa sổ giờ nhận hàng | grep `time_window|window_start|ready_time` rỗng | thiếu (chỉ `deadline`) |
| KPI đúng giờ / thất bại / thống kê | grep `kpi|on_time_rate|statistics|/stats|/reports` ở backend rỗng | thiếu |
| Đối chiếu ETA dự báo vs thực tế | `eta_logs` ghi (`tracking/service.py:63`), đọc lại chỉ qua `eta_history` (`routes_service.py:224`); không có phép so với `completed_at` | thiếu |
| Gợi ý shipper/xe khi giao việc | grep `suggest_shipper|recommend|best_shipper` ở `logistics_ext` rỗng | thiếu |
| Thông báo ngoài ứng dụng (SMS/email/push) | grep `smtp|sms|twilio|fcm|webpush` rỗng; thông báo chỉ là bảng `notifications` (`shared/notifications.py:25`) | thiếu |
| Nguồn giao thông trực tiếp lúc chạy | grep `tomtom` trong `app`, `logistics_ext` rỗng | thiếu (AUD-026) |

## 3. Danh sách bổ sung theo ưu tiên

Tiêu chí: giúp điều phối viên **thấy sớm và xử lý được nguy cơ trễ**, và để số liệu trình bày **trung thực**. Đề xuất chờ duyệt; không tự sửa.

### P1 — làm trước khi trình bày/bảo vệ
| # | Bổ sung | Lý do (gắn mục tiêu) | Mã |
|---|---|---|---|
| P1-1 | Gắn nhãn "mô phỏng" cho trang giao thông; bỏ hệ số bộ lọc bịa và số cứng ở trang chủ (hoặc lọc thật theo ngày) | số liệu minh hoạ không được trông như thật — rủi ro trung thực khi chấm | AUD-026, 029 |
| P1-2 | Giao diện duyệt/từ chối đề xuất tính lại (React hoặc UI tĩnh nhân viên) | đây là bước "hành động" sau cảnh báo trễ; hiện nhân viên nhận thông báo nhưng không làm được gì | AUD-033 |
| P1-3 | Cảnh báo trễ cho mọi điểm còn lại (không chỉ điểm kế tiếp) | cốt lõi của đề tài: báo sớm | AUD-023 |
| P1-4 | Lối thoát cho đơn `IN_DELIVERY` (hủy/gán lại tuyến khi xe hỏng) | nhân viên không xử lý được sự cố thực tế; kết hợp nút "xác nhận giao" thay tự động | AUD-021, 022 |

### P2 — tăng giá trị điều phối
| # | Bổ sung | Lý do | Mã |
|---|---|---|---|
| P2-1 | Client GPS thật (trang shipper dùng `navigator.geolocation`) | chứng minh được ETA/cảnh báo chạy với vị trí thật thay vì phát lại | AUD-030 |
| P2-2 | Báo cáo độ chính xác ETA thực tế + KPI đúng giờ/thất bại (so `eta_logs` với `completed_at`) | biết ETA và cảnh báo có đúng không; đầu vào để hiệu chỉnh `REOPT_*`, bật mô hình rủi ro | AUD-034 |
| P2-3 | Tối ưu và tính lại cho > 5 điểm (heuristic/OR-tools-class) hoặc chặn rõ ràng | giao đô thị thường > 5 điểm | AUD-024 |
| P2-4 | UI sự cố + nhật ký + lịch sử ETA; phát hiện mất GPS (> N phút) | giám sát đủ cho điều phối; tận dụng API đã có | AUD-033, 028 |
| P2-5 | Giao lại/hoàn kho cho đơn `FAILED`, lý do chuẩn hóa | không để đơn cụt | AUD-032 |
| P2-6 | Khách xem ETA/nhận cảnh báo trễ | giảm khiếu nại; dữ liệu đã có sẵn | AUD-031 |

### P3 — mở rộng
| # | Bổ sung | Lý do |
|---|---|---|
| P3-1 | Nguồn giao thông trực tiếp (TomTom/OSRM traffic) ở runtime | ETA phản ứng với kẹt xe tức thời (hiện chỉ hệ số theo giờ) |
| P3-2 | Cửa sổ giờ nhận hàng; ràng buộc thời gian trong tối ưu | mô hình sát thực tế |
| P3-3 | Gợi ý shipper/xe khi giao việc (khoảng cách, tải, workload) | giảm thao tác điều phối |
| P3-4 | Bằng chứng giao hàng (ảnh/chữ ký); thông báo ngoài ứng dụng; lịch bảo trì xe | hoàn thiện vận hành, ít liên quan mục tiêu ETA |

## 4. Vấn đề mới (chỉ dẫn; chi tiết ở `ISSUES.md`)
| Mã | Mức | Tóm tắt | Nghiệp vụ |
|---|---|---|---|
| AUD-029 | MEDIUM | Bộ lọc thời gian trang chủ nhân hệ số cứng, số dự phòng cứng hiển thị như thật | 11, 7 |
| AUD-030 | MEDIUM | Không có client gửi GPS thật; mọi nguồn là phát lại mô phỏng hoặc nhập tay | 6 |
| AUD-031 | LOW | Khách không thấy ETA, không được báo nguy cơ trễ (cảnh báo chỉ gửi nhân viên) | 8, 9 |
| AUD-032 | MEDIUM | Đơn `FAILED` là trạng thái cụt: không giao lại/hoàn kho, lý do tự do, không bằng chứng giao | 8, 9 |
| AUD-033 | MEDIUM | Chức năng điều phối có API nhưng không giao diện nào: duyệt đề xuất tính lại, sự cố, nhật ký, lịch sử ETA | 4, 10, 11 |
| AUD-034 | MEDIUM | Không có vòng phản hồi chất lượng ETA/cảnh báo (không so dự báo với giao thực, không KPI); mô hình rủi ro tắt mặc định và không đóng gói | 5, 11 |

Đã biết, chỉ dẫn lại: AUD-021..028 (mục C), AUD-006/014/016/017 (kiến trúc), AUD-001/010 (ETA).

## 5. Điều chưa kiểm
- Hành vi UI thật trên trình duyệt (chỉ đọc mã; không mở giao diện).
- Có hay không máy chủ/ứng dụng di động ngoài repo gửi GPS thật (repo không có; không thể loại trừ bên ngoài).
- Mức dùng thực tế của `GET /orders` ở React cho từng vai trò; bố cục UI tĩnh trên điện thoại.
- Mô hình rủi ro: chất lượng khi bật (`EXT_RISK_MODEL=1`) — không huấn luyện/chạy để không ghi vào repo.
