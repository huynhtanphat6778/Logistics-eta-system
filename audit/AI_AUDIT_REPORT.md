# Báo cáo tổng — kiểm định AI lần #1

## 1. Tổng quan
| Mục | Giá trị |
|---|---|
| Lần / ngày | #1 / 18/12/2026 |
| Code được kiểm | `16e746f` (main); các commit nhánh audit chỉ thêm `audit/` — đã xác minh: `git diff --stat 16e746f HEAD -- . ':!audit'` rỗng |
| Phạm vi | toàn bộ repo Smart Logistics/ETA: `backend/app`, `backend/src`, `backend/logistics_ext`, `eta_model`, `osm`, `data`, `gps_data`, `scripts`, `frontend`, `docs` (số liệu quy mô: `evidence/2026-12-18.md` §1) |
| Cách làm | mỗi báo cáo do một người thực hiện độc lập viết, một reviewer độc lập đọc lại và đối chiếu (có commit "sửa theo review"); chỉ đọc mã + lệnh không ghi vào repo; không sửa code |
| Kết quả chạy (nền) | pytest `tests` 403 qua; `tests_ext` 138 qua (chạy riêng); vitest 46/46; eslint 0 lỗi/9 cảnh báo; prettier sạch; build thành công. Phủ: `app`+`src` 96%, `logistics_ext` 93% (evidence §2) |
| Báo cáo | CODE_QUALITY, ARCHITECTURE_REVIEW, BUSINESS_LOGIC_REVIEW, FEATURE_GAP, DATA_INTEGRATION, IMPROVEMENT_ROADMAP; sổ vấn đề `ISSUES.md` |
| Thăm dò | các thăm dò chạy thật lưu ở `probes/` (xem `probes/README.md`); chạy lại không ghi vào repo |
| Lưu ý | mọi số ETA/GPS đo trên dữ liệu **mô phỏng**; 0 dòng nhãn ETA đo thật (AUD-039). Không trình bày MAE 1,14 phút là sai số giao hàng thực tế |

## 2. Vấn đề theo mức và trạng thái (39 mã, AUD-001..039)
| Mức | Số | Mã |
|---|---|---|
| CRITICAL | 0 | — (AUD-005 sẽ nâng nếu xác nhận mất dữ liệu) |
| HIGH | 4 | 005 (tạm), 006, 021, 022 |
| MEDIUM | 21 | 002, 003, 007, 010, 012, 014, 015, 016, 017, 023, 024, 025, 026, 027, 029, 030, 032, 033, 034, 035, 039 |
| LOW | 14 | 001, 004, 008, 009, 011, 013, 018, 019, 020, 028, 031, 036, 037, 038 |

| Trạng thái | Số |
|---|---|
| MỞ | 38 |
| ĐANG ĐIỀU TRA | 1 (AUD-005) |
| ĐÃ DUYỆT SỬA / ĐÃ SỬA / BỎ QUA | 0 |

## 3. Mức hoàn thiện 11 nghiệp vụ (chi tiết/bằng chứng: `FEATURE_GAP_REPORT.md` §1)
| # | Nghiệp vụ | Đánh giá | Mã chính |
|---|---|---|---|
| 1 | Transportation Management | Chưa hoàn thiện | 021, 027 |
| 2 | Fleet Management | **Hoàn thiện** (phạm vi CRUD) | 025 |
| 3 | Multi-stop Logistics | Chưa hoàn thiện | 024 |
| 4 | Route Optimization | Chưa hoàn thiện | 033, 024 |
| 5 | ETA Prediction | Chưa hoàn thiện | 034, 023, 010 |
| 6 | GPS Tracking | Chưa hoàn thiện | 030, 022, 006 |
| 7 | Traffic Integration | **Chỉ có giao diện** | 026, 029 |
| 8 | Order Management | Chưa hoàn thiện | 021, 031, 032 |
| 9 | Delivery Management | Chưa hoàn thiện | 022, 032 |
| 10 | Exception Management | Chưa hoàn thiện | 033, 028, 021 |
| 11 | Real-time Monitoring | Chưa hoàn thiện | 029, 034, 016 |

Tổng: Hoàn thiện 1 · Chưa hoàn thiện 9 · Chỉ có giao diện 1 · Thiếu 0. Lõi dự báo ETA được kiểm thử kỹ (403 test, 96% phủ, đo trên dữ liệu mô phỏng); độ chính xác trên giao hàng thật chưa đo được vì không có nhãn đo thật (AUD-039). Điểm yếu nằm ở lớp cảnh báo, hành động của điều phối viên và dữ liệu thật.

## 4. Phát hiện nổi bật
1. **AUD-006 (HIGH)** — `/api/v1` ghi (GPS, tạo/reset chuyến) không cần đăng nhập, cổng 8000 được publish; ai tới được cổng đều làm sai ETA/cảnh báo (suy từ mã, chưa thử bằng request thật).
2. **AUD-022 (HIGH)** — xe chạy ngang 150 m (1 lần GPS) tự động `DELIVERED` và báo khách giao thành công; shipper không sửa được.
3. **AUD-021 (HIGH)** — đơn `IN_DELIVERY` không có lối thoát khi xe hỏng/shipper bị khóa.
4. **AUD-023** — cảnh báo trễ chỉ xét điểm kế tiếp: đúng cốt lõi "báo sớm" của đề tài bị thiếu.
5. **AUD-026 / AUD-029 / AUD-039** — trang giao thông 100% mô phỏng không nhãn, trang chủ nhân hệ số bịa, nhãn ETA là ước tính nhà cung cấp bản đồ (MAE 1,14 phút là độ khớp với ước tính): rủi ro trung thực khi bảo vệ.
6. **AUD-033 / AUD-030 / AUD-034** — API điều phối có mà không có giao diện; không có client GPS thật; không có vòng phản hồi chất lượng ETA.
7. **AUD-010** — nuốt lỗi: mô hình trả cờ "an toàn" giả khi kiểm miền bị lỗi.
8. **AUD-005 (đang điều tra)** — báo mất tài khoản sau `start.ps1`; chưa kết luận.

Thứ tự xử lý đề xuất: `IMPROVEMENT_ROADMAP.md`.

## 5. Điều chưa kiểm
- OpenGIS (`maps.opengis.vn`) và OSRM demo thật: mạng sandbox bị chặn; thăm dò dùng OSRM tắt/dự phòng (AUD-002).
- GPS thật: không có client trong repo; chỉ dữ liệu tổng hợp/phát lại. Race `fail_stop` vs GPS chưa tái hiện.
- Dữ liệu trên máy người dùng (AUD-005 — chờ kết quả PowerShell). AUD-003: nguyên nhân chưa điều tra; 4 test lỗi khi chạy chung do controller chạy, người viết không chạy lại.
- Mọi thăm dò nghiệp vụ (AUD-021..027) chạy với OSRM tắt (ETA dự phòng), mạng OSRM/OpenGIS thật chưa thử; mã thăm dò đã lưu ở `probes/` để chạy lại và đóng vấn đề.
- Chạy nhiều worker, tải `/monitor` với dữ liệu thật, tăng trưởng `gps_locations`/`eta_logs` theo thời gian; chỉ suy từ mã.
- Không gửi request thật tới `/api/v1` để chứng minh AUD-006; không quét lỗ hổng phụ thuộc.
- Giao diện trên trình duyệt/điện thoại (chỉ đọc mã); thẩm mỹ UI nằm ngoài phạm vi.
- Mô hình rủi ro khi bật `EXT_RISK_MODEL=1`; chạy lại `gps_simulator build`/`prepare_*` (script ghi file nên không chạy); độ phủ `eta_model/`, `osm/`, `scripts/`, frontend chưa đo.

## 6. Nhật ký các lần kiểm định
| Lần | Ngày | Commit code được kiểm | Mới | Đã đóng | Còn mở (tổng) |
|---|---|---|---|---|---|
| #1 | 18/12/2026 | `16e746f` (main; nhánh audit chỉ thêm `audit/`) | 39 (AUD-001..039) | 0 | 39 (38 MỞ + 1 ĐANG ĐIỀU TRA) |
| #2 | — | — | — | — | — |

Cách thêm một hàng: ghi `git rev-parse --short HEAD`, đếm mã mới/đóng trong `ISSUES.md`, cập nhật bảng trên và bảng "Các lần kiểm định" trong `README.md`.
