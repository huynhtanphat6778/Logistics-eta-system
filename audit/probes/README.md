# probes/ — thăm dò nghiệp vụ (bằng chứng cho AUD-021..027)

Các test này **không có `assert`**: chúng chạy một kịch bản qua API `/ext/api` (FastAPI `TestClient`, CSDL SQLite `:memory:`, OSRM tắt nên ETA dùng đường dự phòng) và **in kết quả quan sát** để đối chiếu với mục `Hiện trạng` trong `ISSUES.md`. Chúng không phải test hồi quy; khi một vấn đề được sửa, kết quả in ra phải đổi, rồi mới chuyển mục tương ứng sang `ĐÃ SỬA`.

## Chạy (chỉ đọc, từ `backend/`)
```
cd backend
PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -s ../audit/probes -p no:cacheprovider
```
- `-s` bắt buộc để thấy dòng `print`; không có nó chỉ thấy `7 passed`.
- `conftest.py` đặt `TRIP_DB_PATH=:memory:`, `EXT_DB_PATH=:memory:`, `OSRM_BASE_URL=http://127.0.0.1:9` trước khi import `app`; không ghi file vào repo. `PYTHONDONTWRITEBYTECODE=1` và `-p no:cacheprovider` tránh `__pycache__`/`.pytest_cache` do pytest tạo ra trong `audit/`.
- Dùng lại fixture/helper của `backend/tests_ext/test_ext_flow.py` (đọc, không sửa).

## Bảng thăm dò
| Test | Chứng minh | AUD | Kết quả mong đợi (tại `16e746f`) |
|---|---|---|---|
| `test_probe.py::test_p1_breakdown_deadend` | xe hỏng giữa tuyến: đơn còn lại kẹt `IN_DELIVERY`; hủy/gán lại/thêm vào tuyến đều 409; xe `MAINTENANCE` vẫn nhận tuyến mới | 021, 025 | `cancel b 409`, `reroute b->ship2 409`, `new route with MAINTENANCE vehicle 201` |
| `test_probe.py::test_p2_drive_by` | một ping cách điểm giao ~110 m ⇒ đơn `DELIVERED`, khách nhận "Giao hàng thành công"; báo thất bại sau đó bị từ chối | 022 | `completed_stops ['ORD000001']`, `order DELIVERED`, `fail after 409` |
| `test_probe.py::test_p3_locked_shipper` | khoá shipper đang giao: đơn vẫn `IN_DELIVERY`, không hủy/gán lại được, không có route hủy tuyến | 021 | `cancel 409`, `reroute 409`, `route IN_PROGRESS`, `routes endpoints []` |
| `test_probe.py::test_p4_no_vehicle_capacity` | đơn 90.000 kg cho shipper chưa có xe vẫn tạo được tuyến | 025 | `90 tấn không xe 201` |
| `test_probe.py::test_p5_downstream_alert` | điểm thứ 2 `late` trong `stop_etas` nhưng `/alerts` rỗng, `delay_risk` tổng `on_time`, không có đề xuất tính lại | 023 | `alerts []`, `stop_etas [... 'late']`, `suggestions []` |
| `test_probe.py::test_p7_over5` | 6 điểm với `optimize=true` ⇒ không tối ưu (`optimized = 0`); 3 điểm ⇒ `1` | 024 | `optimized = 0` rồi `= 1` |
| `test_race.py::test_race` | hai luồng `POST /routes` cùng shipper (chèn trễ 0,5 s vào `optimize_sequence` mô phỏng OSRM chậm) cùng được 201: một shipper có 2 tuyến `PLANNED` | 027 | `status codes {…: 201, …: 201}` và 2 tuyến cùng `shipper_id` (điều kiện cạnh tranh: kết quả có thể phụ thuộc lịch luồng) |

AUD-026 (trang giao thông 100% mô phỏng) và AUD-039 (nhãn ETA) dùng pandas đọc CSV, không có thăm dò ở đây (lệnh nằm trong mục chi tiết của mỗi AUD).

## Kết quả lần chạy ngày 18/12/2026
`7 passed in 8.12s`; các dòng `print` khớp cột "Kết quả mong đợi". `git status --short` sau khi chạy: chỉ có thư mục `audit/probes/` chưa theo dõi (trước khi commit), không có file nào khác bị tạo.
