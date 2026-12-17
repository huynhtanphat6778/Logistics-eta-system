# Phần mở rộng: quản lý giao hàng nhiều điểm

Gói `backend/logistics_ext` bổ sung tài khoản, khách hàng, đơn hàng, shipper, tuyến nhiều điểm, cảnh báo giao trễ và thông báo.
Nó **chạy cạnh** hệ thống ETA gốc và không sửa `app/`, `src/`, `eta_model/` hay dữ liệu; chỉ gọi các hàm công khai
(tạo chuyến, nhận GPS + tính ETA, tối ưu thứ tự giao). Hướng dẫn chạy và danh sách chức năng: `backend/logistics_ext/README.md`.

## Vị trí trong kiến trúc
```
Giao diện /ext (HTML tĩnh)  ->  /ext/api/*  (logistics_ext: tài khoản, đơn, tuyến, cảnh báo, thông báo; SQLite riêng)
                                      |  gọi hàm công khai
                                      v
                    app.api.v1 (tạo chuyến, /gps/ingest, /routes/multistop)  ->  OSRM + Random Forest ETA
```

## Phân quyền
| Thao tác | Khách | Nhân viên | Shipper | Admin |
|---|---|---|---|---|
| Đăng ký / đăng nhập | có | tạo bởi admin | tạo bởi admin | tạo bởi admin |
| Tạo, sửa (khi Mới tạo), hủy đơn của mình | có | – | – | – |
| Xác nhận, sửa, hủy đơn; phân công; xem cảnh báo và tiến độ | – | có | – | có |
| Bắt đầu giao, gửi GPS, báo giao thất bại (tuyến của mình) | – | – | có | – |
| Tạo tài khoản nhân viên/shipper | – | – | – | có |

## Ba cơ chế "rủi ro trễ" — khác mục đích, không trùng lặp (audit 12/2026, F-07)

Dự án có 3 khái niệm cùng tên miền "rủi ro trễ"/"delay risk" nằm ở 3 file khác nhau — đã xác minh
bằng đọc code: đây là 3 cơ chế có mục đích thật sự khác nhau, không phải viết lại trùng lặp, nhưng
dễ gây nhầm cho người đọc code mới nếu không có chỗ nào giải thích ranh giới. Tóm tắt:

- **`app/services/realtime_eta_service.py`** (nhãn `delay_risk` gốc): hệ ETA **cũ**, theo dõi
  1 điểm kế tiếp của 1 chuyến — tính ETA realtime cho điểm đó và gắn nhãn delay_risk đơn giản
  (so ETA với deadline). Đây là cơ chế hiển thị mặc định, luôn bật.
- **`backend/src/delay_risk_detector.py`** (`assess`/`decide_reoptimization`, dùng trong
  `logistics_ext/services/route_optimization/reopt_service.py`): tính lại ETA cho **mọi điểm còn
  lại** của một tuyến nhiều điểm (không chỉ điểm kế tiếp) sau mỗi lần nhận GPS, phân loại rủi ro
  trễ từng đơn, và quyết định
  có nên tính lại thứ tự tuyến hay không. Đây là phần "cảnh báo nguy cơ trễ hạn" + "tính lại tuyến
  khi có sự cố" thật sự của đề tài — chạy qua `logistics_ext`, không đụng `app/`.
- **`logistics_ext/ml/risk_model.py`**: mô hình hồi quy phân vị học máy, **tùy chọn, tắt mặc định**
  (bật bằng `EXT_RISK_MODEL=1`, xem mục dưới) — một cách ước lượng rủi ro trễ khác, thay thế được
  cho phần phân loại rủi ro của `delay_risk_detector.py` khi bật, nhưng không bắt buộc.

Không cơ chế nào ở trên thay thế hoàn toàn cơ chế kia; mỗi cái phục vụ một lớp khác nhau (hệ cũ
theo dõi đơn lẻ / hệ mở rộng theo dõi cả tuyến / mô hình ML tùy chọn).

## Đánh giá cảnh báo trễ
`scripts/eval_delay_warning.py` phát lại 30 chuyến GPS mô phỏng (6 kịch bản S01–S06), gọi đúng hàm tính ETA của hệ thống và đo
sai số ETA, precision/recall của cảnh báo, tỉ lệ bỏ sót. Kết quả: `docs/report/danh_gia_canh_bao_tre.md`.
Chạy `--offline` để đo đường ETA dự phòng; đặt `OSRM_BASE_URL` tới OSRM thật để đo đường ML.

## Kiểm thử
`cd backend && python -m pytest tests_ext -c pytest_ext.ini --cov=logistics_ext` (CI: `.github/workflows/ci-ext.yml`).

## Mô hình cảnh báo trễ bằng học máy (tùy chọn)
Hồi quy phân vị cho cảnh báo trễ, tắt mặc định: `python scripts/train_risk_model.py --offline`, rồi chạy với `EXT_RISK_MODEL=1`.
Kết quả đo và giới hạn: `docs/danh_gia_ml_dl.md`.
