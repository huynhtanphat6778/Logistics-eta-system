# Lộ trình cải tiến — lần kiểm định #1 (18/12/2026)

Code được kiểm: `16e746f` (các commit nhánh audit chỉ thêm `audit/`; đã xác minh `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng). Chi tiết từng vấn đề: `ISSUES.md`. Danh sách bổ sung P1/P2/P3 gốc: `FEATURE_GAP_REPORT.md` §3.

**Quy tắc:** AI chỉ kiểm định. **Mọi thay đổi code/cấu hình/dữ liệu nằm ngoài `audit/` đều cần người dùng duyệt trước** (cột "Cần duyệt" bên dưới là việc cụ thể, không phải ngoại lệ). Công sức: S ≤ 0,5 ngày · M ≈ 1–3 ngày · L > 3 ngày (ước lượng thô, chưa đo).

**Mục tiêu dẫn đường:** điều phối viên nhận ETA đáng tin và cảnh báo trễ đúng lúc, và số liệu trình bày không bị coi là thật khi là mô phỏng. Thứ tự: xác minh → trung thực/an toàn → lõi ETA + điều phối → vòng phản hồi → vận hành → dọn nợ.

## Tổng quan

| Đợt | Mục tiêu | AUD | Công sức | Phụ thuộc |
|---|---|---|---|---|
| 0 | Xác minh, không đổi code | 005, 002 | S | — (chờ người dùng) |
| 1 | Trung thực số liệu + chốt cổng ghi | 006, 026, 029, 039, 035, 018 | M | — |
| 2 | Cảnh báo trễ tin cậy + lối thoát điều phối | 010, 022, 021, 023, 027, 025, 028, 001, 033 | L | 010 trước; 022 trước 021/028 |
| 3 | Vòng phản hồi chất lượng + dữ liệu thật | 032, 034, 030, 024, 031, 003 | L | 030 trước 034 (cần giao thật để đối chiếu) |
| 4 | Vận hành / mở rộng | 014, 015, 016, 017, 019, 036, 037, 038 | M–L | 017 sau 006 |
| 5 | Dọn nợ kỹ thuật | 007, 008, 009, 011, 012, 013, 020, 004 | M | 008 cùng 007 |

Đủ 39 mã (2+6+9+6+8+8), mỗi mã đúng một đợt.

## Đợt 0 — Xác minh (không đổi code)
- **Mục tiêu:** làm rõ hai điều chưa kiểm được từ sandbox, trước khi quyết định gì khác.
- **AUD:** AUD-005 (HIGH tạm, đang điều tra), AUD-002 (MEDIUM).
- **Cần duyệt/cần người dùng:** (a) chạy lệnh PowerShell kiểm DB trên máy bạn (đường dẫn `EXT_DB_PATH`, kích thước/ngày sửa file `logistics_ext.db`, biến `EXT_ADMIN_*`) rồi gửi kết quả; (b) chạy `scripts/e2e_map` hoặc mở bản đồ thật trên máy có mạng tới `maps.opengis.vn`. Nếu AUD-005 xác nhận mất dữ liệu: nâng CRITICAL và đề xuất cảnh báo/sao lưu DB (thuộc đợt 1, chờ duyệt).
- **Công sức:** S. **Rủi ro:** AUD-005 phụ thuộc dữ liệu trên máy người dùng nên có thể không kết luận được; nếu đúng là mất dữ liệu thì phải ưu tiên trên mọi đợt khác.

## Đợt 1 — Trung thực số liệu + chốt cổng ghi
- **Mục tiêu:** không để dữ liệu mô phỏng/hệ số bịa hiển thị như thật; đóng cổng ghi không đăng nhập.
- **AUD:** AUD-006 (HIGH), AUD-026, AUD-029, AUD-039, AUD-035 (MEDIUM), AUD-018 (LOW) — AUD-035 và AUD-018 là sửa tài liệu.
- **Cần duyệt:**
  - AUD-006: chọn phương án (a) token/khóa dịch vụ cho route ghi của `app`, (b) rate limit + giới hạn kích thước, hoặc (c) chỉ ghi chú không mở cổng 8000 ra ngoài. Sửa `app/` (vùng bảo vệ) và `frontend/src/services/trackingApi.js` nếu chọn (a).
  - AUD-026, AUD-029: gắn nhãn "mô phỏng" trang giao thông; bỏ hệ số 1,0/0,96/0,92 và số dự phòng cứng ở trang chủ, hoặc lọc thật theo ngày (sửa `frontend/`).
  - AUD-039, AUD-035, AUD-018: sửa README mô hình/từ điển dữ liệu/tài liệu kiến trúc (sửa `docs/`, `eta_model/` README).
- **Công sức:** M (006 là M; còn lại S). **Rủi ro:** chặn auth làm hỏng trang Theo dõi chuyến nếu quên cập nhật client (đã ghi ở AUD-006); gỡ hệ số lọc làm thay đổi giao diện đã demo — cần thống nhất trước.

## Đợt 2 — Cảnh báo trễ tin cậy + lối thoát điều phối (lõi đề tài)
- **Mục tiêu:** cảnh báo trễ đúng cho mọi điểm còn lại, nhân viên xử lý được sự cố, trạng thái giao hàng không tự sai.
- **AUD:** AUD-010 (làm đầu: ghi log, hết trả cờ "an toàn" giả), AUD-022 (HIGH), AUD-021 (HIGH), AUD-023, AUD-027, AUD-025, AUD-033 (MEDIUM), AUD-028, AUD-001 (LOW).
- **Cần duyệt:**
  - AUD-010: thêm log ở `eta_model/`, `app/`, `osm/`; đổi giá trị trả về khi kiểm miền lỗi (vùng bảo vệ).
  - AUD-022: thay "ngang qua 150 m = đã giao" bằng nút xác nhận của shipper (hoặc yêu cầu dừng đủ lâu); quyết định hành vi mới trong `logistics_ext` + UI.
  - AUD-021, AUD-028: thêm chuyển trạng thái ngược/hủy-gán lại tuyến cho `IN_DELIVERY`; nối sự cố ↔ trạng thái đơn (sửa máy trạng thái `lifecycle.py`).
  - AUD-023: cảnh báo cho mọi điểm sau, thống nhất ngưỡng `at_risk` và định nghĩa "giao xong" (3 nơi).
  - AUD-027, AUD-025: đưa kiểm điều kiện vào cùng giao dịch `create_route`; chặn xe `MAINTENANCE`, quy định xử lý khi thiếu cân/xe.
  - AUD-033: giao diện duyệt/từ chối đề xuất tính lại, sự cố, nhật ký (React hoặc UI tĩnh).
  - AUD-001: tính quãng đường tới điểm thất bại/hủy hoặc bỏ chuyến có điểm đó khỏi ước lượng nhịp.
- **Công sức:** L (021/022/023/033 mỗi mục M–L). **Rủi ro:** thay đổi máy trạng thái ảnh hưởng đồng thời test (403 + 138) và UI tĩnh; AUD-022 đổi hành vi mà bộ test hiện đang xác nhận — cần cập nhật test có duyệt; 021 va chạm AUD-032 (nên thiết kế chung với đợt 3).

## Đợt 3 — Vòng phản hồi chất lượng + dữ liệu thật
- **Mục tiêu:** biết ETA/cảnh báo đúng đến đâu trên giao hàng thật; không để đơn cụt.
- **AUD:** AUD-030 (làm đầu), AUD-034, AUD-032, AUD-024 (MEDIUM), AUD-031 (LOW), AUD-003 (MEDIUM).
- **Cần duyệt:**
  - AUD-030: client GPS thật (trang shipper dùng `navigator.geolocation`) — thêm file frontend, quyền vị trí.
  - AUD-034: báo cáo so ETA dự báo với `completed_at`, KPI đúng giờ/thất bại; quyết định bật `EXT_RISK_MODEL` và đóng gói file `.joblib` (đổi cấu hình/docker-compose).
  - AUD-032: giao lại/hoàn kho cho `FAILED`, lý do chuẩn hóa (thêm trạng thái/bảng: đổi schema).
  - AUD-024: tối ưu > 5 điểm (heuristic) hoặc chặn/ báo rõ; có thể cần thư viện mới (cài thư viện cần duyệt).
  - AUD-031: hiển thị ETA/cảnh báo trễ cho khách.
  - AUD-003: điều tra cô lập trạng thái toàn cục giữa `tests` và `tests_ext` (sửa test).
- **Công sức:** L. **Rủi ro:** AUD-034 chỉ có ý nghĩa nếu có dữ liệu giao thật (hiện 0 nhãn đo thật — AUD-039); đổi schema (AUD-032) cần di trú dữ liệu; thêm thư viện tối ưu làm tăng bề mặt bảo trì.

## Đợt 4 — Vận hành / mở rộng
- **Mục tiêu:** chạy đúng khi nhiều worker/nhiều xe; giảm gọi ngoài không cần thiết.
- **AUD:** AUD-014, AUD-015, AUD-016, AUD-017 (MEDIUM), AUD-019, AUD-036, AUD-037, AUD-038 (LOW).
- **Cần duyệt:** AUD-014 trước tiên ghi tài liệu vận hành "1 worker" (S), rồi mới quyết định chuyển kho trạng thái ra ngoài tiến trình (L, đổi kiến trúc); AUD-015 tách gọi OSRM khỏi khóa DB toàn cục; AUD-016 sửa N+1/deepcopy/phân trang `/monitor`; AUD-017 thêm đối soát hai cổng ghi (sau đợt 1); AUD-019/036/037 thống nhất client OSRM, User-Agent, giới hạn tốc độ, timeout; AUD-038 tài liệu hóa hợp đồng `order_id`/`order_code`.
- **Công sức:** M–L. **Rủi ro:** thay đổi khóa/giao dịch dễ gây deadlock hoặc lệch dữ liệu; chưa đo tải thật (chỉ suy từ mã), nên nên đo trước khi đầu tư (hỏi lại người dùng có cần tới quy mô nào).

## Đợt 5 — Dọn nợ kỹ thuật
- **Mục tiêu:** giảm trùng lặp, mã chết, file quá dài; không đổi hành vi.
- **AUD:** AUD-007 (MEDIUM), AUD-012 (MEDIUM), AUD-008, AUD-009, AUD-011, AUD-013, AUD-020, AUD-004 (LOW).
- **Cần duyệt:** xóa/hợp nhất `route_selector` trùng (007, cùng 008 vì haversine), xóa code chết gồm `predict_eta.py` + `.joblib` (011), tách file/hàm dài (012), vệ sinh bảo mật (013), sửa adapter/test kiến trúc (020); AUD-004 mặc định để nguyên (vùng bảo vệ, chỉ ghi chú khi trình bày).
- **Công sức:** M. **Rủi ro:** thay đổi thuần cấu trúc nên cần test xanh trước/sau; nên làm sau đợt 2–3 để không refactor rồi sửa lại cùng chỗ (AUD-012 trùng các trang đợt 1/2/3). Có thể hoãn nếu hết thời gian đồ án.

## Nếu chỉ có thời gian cho một phần
Đợt 0 + đợt 1 (trước bảo vệ, rủi ro trung thực/an toàn), rồi AUD-010, 022, 023 trong đợt 2. Mỗi đợt nên là một PR riêng, được duyệt từng đợt.
