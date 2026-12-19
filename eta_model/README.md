# 🚚 Smart Logistics - ML Travel Time Prediction (ETA)

Mô hình Machine Learning dự báo thời gian di chuyển (Travel Time / ETA) hỗ trợ lựa chọn tuyến đường giao hàng trên một số hành lang giao thông tại TP.HCM.

---

## 📌 Tổng quan Tuần 02
- **Tác giả:** Nguyễn Quỳnh Phiếu
- **Nhiệm vụ:** Tiền xử lý dữ liệu, xây dựng Baseline Model, huấn luyện Random Forest Regressor và đóng gói Pipeline (`.joblib`).
- **Dữ liệu huấn luyện:** `trips_features.csv`

---

## 📊 Kết quả Huấn luyện & Đánh giá Model

| Chỉ số đánh giá | Baseline Model | Random Forest Regressor | Đánh giá |
| :--- | :--- | :--- | :--- |
| **MAE (Sai số trung bình)** | **5.63 phút** | **2.99 phút** | Giảm 46.89% sai số |
| **Tỷ lệ sai số $\le 10$ phút** | **90.9%** | **100.0%** | Đạt mục tiêu đồ án |
| **Độ phù hợp $R^2$ Score** | *N/A* | **0.836** | Giải thích tốt 83.6% dữ liệu |

---

---

## 🛣️ Model ETA cho website (tuần 4): `route_eta_model.joblib`

Model mới được backend dùng trong `POST /api/v1/routes/compare` để dự báo ETA cho **mọi tuyến OSRM trả về**.

**Vì sao cần model mới:** model `rf_model_pipeline.joblib` học theo `route_id` (R1/R2/R3). Tuyến OSRM trên website có id R01, R02… nên model cũ coi như không biết tuyến, và mọi tuyến dài hơn 7.5 km ra cùng một ETA.

**Cách hoạt động**
- Model học **hệ số kẹt xe** = thời gian thực tế / thời gian tham chiếu (thời gian OSRM của tuyến).
- Đặc trưng: `distance_km, ref_speed_kmh, time_of_day_h, day_of_week, is_weekend, is_peak`. Không dùng `route_id`.
- ETA dự báo = thời gian OSRM của tuyến × hệ số kẹt xe. Hai tuyến khác nhau ra ETA khác nhau vì thời gian OSRM, quãng đường và tốc độ tham chiếu khác nhau.
- Code: `ml/inference/eta_features.py` (đặc trưng dùng chung cho train và backend), `ml/inference/route_eta_model.py` (dự báo), `ml/training/train_route_eta_model.py` (huấn luyện + đánh giá).

**Huấn luyện lại** (từ thư mục gốc repo, máy có mạng để lấy thời gian OSRM):
```bash
python ml/training/train_route_eta_model.py
```
Script tự dùng `data/trips_history.csv`, `data/tomtom_trips.csv` và `data/measured_trips.csv` nếu có. Kết quả: `ml/models/route_eta_model.joblib` và báo cáo `ml/models/route_eta_model.metrics.json`. Backend tự nạp lại model mới, không cần khởi động lại.

**Kết quả hiện tại** (train ngày 2026-12-12, 3.642 dòng, MAE tính bằng phút; nguồn: `models/route_eta_model.metrics.json`)

| Kiểm tra | Baseline (TB theo tuyến) | RF cũ (route_id) | RF mới |
| :--- | :---: | :---: | :---: |
| Tập test chia theo thời gian (n=326) | 4.64 | 1.02 | 1.14 |
| Tuyến R1 (chưa thấy khi train, n=542) | 2.65 | 6.88 | 7.93 |
| Tuyến R2 (chưa thấy khi train, n=542) | 5.08 | 3.15 | 3.25 |
| Tuyến R3 (chưa thấy khi train, n=542) | 6.90 | 4.99 | 6.58 |

Trên tuyến chưa thấy khi train, RF mới chỉ rõ ràng tốt hơn baseline ở R2; ở R3 chỉ nhỉnh hơn về MAE (6.58 so với 6.90) và kém hơn về tỷ lệ sai ≤ 10 phút (84.1% so với 89.1%); ở R1 kém hơn cả hai (MAE 7.93 so với 2.65; 80.4% so với 99.6%).

**Giới hạn cần ghi trong báo cáo**
- **Toàn bộ nhãn là ước tính của nhà cung cấp bản đồ, không có dòng đo thật**: `rows_by_source` = `map_api_forecast` 2.016, `map_api_live` 885, `map_estimate` 741, không có `measured`; trong `data/trips_history.csv`, `actual_travel_time` bằng `est_time_min` ở 3.642/3.642 dòng. Vì vậy MAE 1.14 phút ở trên là **độ khớp giữa mô hình và ước tính của bản đồ**, không phải sai số so với thời gian xe chạy thực.
- Chỉ MAE trên nguồn `measured` (xem `data/measured/README.md`) mới phản ánh độ chính xác thực tế; hiện chưa có.
- Thời gian tham chiếu của lần train này là OSRM (`reference.osrm` = 3.642); các lần train trước từng dùng xấp xỉ `route_p05_approx` khi không gọi được OSRM.

---

## 📁 Cấu trúc Thư mục

```text
DATT_Smartlogistics/
├── trips_features.csv         # Dữ liệu chuyến đi thực tế & mô phỏng
├── baseline.py                # Script chạy mô hình Baseline
├── train_pipeline.py          # Script huấn luyện ML & đóng gói Pipeline
├── rf_model_pipeline.joblib   # Model Pipeline đã đóng gói cho Backend
└── .gitignore                 # File cấu hình bỏ qua thư mục rác Git