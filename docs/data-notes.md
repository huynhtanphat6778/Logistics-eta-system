# Ghi chú chất lượng dữ liệu

Kiểm tra ngày 01/12/2026 trên `data/trips_history.csv` (741 chuyến, `label_type = map_estimate`,
`data_source = manual`), `data/tomtom_trips.csv` (2.016 dòng, `map_api_forecast`) và
`data/raw/osrm_reference.csv`.

## 1. Tọa độ R1-R3 khớp nhau giữa các nguồn

Điểm đầu/cuối của R1, R2, R3 giống hệt nhau trong trips_history, TomTom và OSRM.
Chênh lệch dưới đây **không** do nhập sai tọa độ.

## 2. Quãng đường trong trips_history là ước lượng thủ công

| Tuyến | Đường chim bay | OSRM | TomTom | trips_history (`distance_km`) |
|---|---|---|---|---|
| R1 | 3,56 km | 4,94 km | 4,96 km | 5,1-6,5 km (trung vị 5,3) |
| R2 | 3,11 km | 3,80 km | 3,81 km | 5,3-6,7 km (trung vị 6,6) |
| R3 | 2,33 km | 3,94 km | 3,54 km | 4,9-7,6 km (trung vị 5,3) |

- `distance_km` lấy từ tổng `length_km_est` trong `data/road_segments.csv`; mọi đoạn có
  `coord_source = manual_approx`, `needs_verification = 1`.
- R1 và R3 cùng tổng 5,31 km dù R3 ngắn hơn hẳn (đường chim bay 2,3 km so với 3,6 km):
  nhiều khả năng R3 bị chép số của R1.
- `distance_km` còn thay đổi theo từng chuyến và có tương quan dương với thời gian đi
  (R1: 0,32; R3: 0,20). Đây là "rò rỉ nhãn" nhẹ: model cũ theo `route_id` đạt MAE 0,95
  phút một phần nhờ cột này. Trên website quãng đường luôn đến từ OSRM, không có lợi thế đó.

## 3. Hai nguồn nhãn chênh nhau 1,3-2,8 lần

Thời gian trung bình (phút) cùng cặp điểm, cùng giờ:

| Giờ | R1 history | R1 TomTom | R2 history | R2 TomTom | R3 history | R3 TomTom |
|---|---|---|---|---|---|---|
| 6h | 11,8 | 9,6 | 14,1 | 10,9 | 16,2 | 7,7 |
| 8h | 15,2 | 10,8 | 15,7 | 14,0 | 20,2 | 8,0 |
| 12h | 14,2 | 10,5 | 15,7 | 13,8 | 19,8 | 7,9 |
| 17h | 19,4 | 12,6 | 18,5 | 18,1 | 31,2 | 8,8 |
| 22h | 15,8 | 9,3 | 17,7 | 10,3 | 22,2 | 7,4 |

Trung bình history / TomTom: R1 1,47 lần, R2 1,28 lần, **R3 2,8 lần**.
TomTom cho R3 gần như không đổi trong ngày (7,4-8,8 phút): hoặc TomTom ít dữ liệu kẹt xe
cho hầm Thủ Thiêm, hoặc đường TomTom chọn không đi qua hầm.

## 4. Ảnh hưởng tới model

Model mới học cả hai nguồn. Nó "tách" được hai nguồn nhờ quãng đường khác nhau
(trips_history 5-7 km, TomTom 3,5-5 km) nên MAE trên tập test trông rất tốt (1,35 phút).
Khi cho cả hai nguồn dùng chung quãng đường OSRM (`--use-osrm-distance`), model không
còn tách được và phải lấy trung bình hai nhãn mâu thuẫn:

| Cách lấy quãng đường | MAE test (RF mới) | Sai ≤ 10 phút | Tuyến chưa thấy R1 / R2 / R3 |
|---|---|---|---|
| distance_km của dữ liệu (mặc định) | 1,35 | 100% | 7,09 / 2,39 / 6,42 |
| quãng đường OSRM | 4,20 | 91,3% | 2,78 / 4,72 / 3,03 |

Cả hai đều đạt mục tiêu đề tài (MAE ≤ 10, ≥ 70% sai ≤ 10 phút) **trên nhãn ước tính**,
nhưng không con số nào là độ chính xác thực tế.

## 5. Đề xuất

1. **Đo thật vài chuyến trên R3** (và R1, R2) ở giờ cao điểm chiều. Đây là cách duy nhất
   biết nguồn nào đúng (xem `data/measured/README.md`).
2. Kiểm tra lại trên Google Maps tuyến R3 qua hầm: quãng đường và thời gian; sửa
   `length_km_est` của SEG09-SEG12 nếu đúng là chép nhầm từ R1.
3. Tạm thời trong báo cáo: trình bày **cả hai** cách ở mục 4 và nêu rõ hai nguồn nhãn mâu
   thuẫn; khi có dữ liệu đo thật thì chọn nguồn khớp hơn (hoặc chỉ train bằng nguồn đó:
   `--data data/<file>.csv`).

## 6. Nhãn ETA toàn bộ là ước tính của nhà cung cấp bản đồ (AUD-039, kiểm 19/12/2026)

Trong `data/trips_history.csv` (3.642 dòng) `actual_travel_time` **bằng** `est_time_min` ở 3.642/3.642 dòng
(sai khác tối đa 0,0). `label_type`: `map_api_forecast` 2.016, `map_api_live` 885, `map_estimate` 741;
**không có dòng `measured`** (`data/measured/` chưa có dữ liệu). Hệ quả: MAE của mô hình (ví dụ 1,14 phút ở
`eta_model/models/route_eta_model.metrics.json`) là độ khớp với ước tính của bản đồ, **không** phải sai số so với
thời gian xe chạy thực. Khi viết báo cáo dùng cụm "nhãn của nhà cung cấp bản đồ", không dùng "dữ liệu thật".

## 7. Hồ sơ dữ liệu lệch thực tế (AUD-035, kiểm 19/12/2026)

`data/` và `gps_data/` là vùng dữ liệu không sửa, nên các chỗ lệch dưới đây chỉ được ghi nhận ở đây.

**`data/data_dictionary.xlsx` (sheet `Tu_dien_du_lieu`) cũ so với `data/trips_history.csv`:**
- Từ điển có 20 cột; 6 cột không có trong CSV: `time_slot_label`, `osrm_est_duration_min`, `actual_duration_min`,
  `provider`, `raw_geometry_points`, `notes`. 27/41 cột của CSV không được mô tả.
- Kiểu/giá trị mẫu lệch: từ điển ghi `route_id` mẫu `R01` (CSV dùng `R1`), `time_slot` kiểu số nguyên (CSV dùng
  chuỗi `dem`, `toi`...).
- Từ điển quy định `actual_duration_min` "để trống nếu chỉ tra cứu bản đồ", nhưng `actual_travel_time` của CSV
  điền đủ và bằng `est_time_min` (mục 6): đừng hiểu các cột `actual_*` là thời gian đo thật.
- Việc cần làm (khi được phép sửa `data/`): cập nhật từ điển theo 41 cột thực và định nghĩa `label_type`.

**`gps_data/` — script và báo cáo trỏ đường dẫn không còn:**
- `gps_data/scripts/gps_simulator.py build` (dòng ~330-331) và `gps_data/scripts/traffic_summary.py` (dòng ~121) đọc
  `gps_data/processed/traffic_observations.csv`; file này không tồn tại (nằm ở `data/traffic_observations.csv`;
  `gps_data/processed/` chỉ có `delivery_orders.csv`, `traffic_summary.csv`). Chạy `build` từ cấu trúc hiện tại sẽ
  lỗi `FileNotFoundError`. Hai script này nằm trong `gps_data/` nên **chưa sửa**; cách chạy tạm: sao chép (không
  di chuyển) `data/traffic_observations.csv` vào `gps_data/processed/` trước khi chạy, hoặc sửa `PROCESSED` khi được duyệt.
- `gps_data/reports/data_quality_report.md` (dòng 3, 27, 207) nêu `prepare_week4_data.py` và đường dẫn
  `data/simulated/…`, `data/scripts/…`: script này không còn trong repo và các file nay nằm ở `gps_data/`.
- Hệ quả: chưa tái lập được 19.645 điểm GPS mô phỏng và `traffic_summary.csv` chỉ từ mã trong repo; dữ liệu hiện
  có vẫn đọc được và gắn cờ đúng (`is_simulated`, `data_source`).

## 8. Giao thông trên trang web là dữ liệu mô phỏng (AUD-026)

`GET /api/v1/traffic/summary` chỉ phục vụ các dòng `observation_level = segment` của `data/traffic_observations.csv`
(2.964 dòng, 100% `is_simulated = 1`). Từ 19/12/2026 phản hồi có `is_simulated`, `simulated_ratio` và `data_source`
(`simulated` / `mixed` / `measured` / `none`), và trang "Giao thông theo tuyến" hiện nhãn "Dữ liệu mô phỏng".
ETA không dùng nguồn giao thông trực tiếp.
