# Logistics-eta-system

Ứng dụng Machine Learning dự báo thời gian di chuyển và website hỗ trợ lựa chọn tuyến đường giao hàng trên một số hành lang giao thông tại TP.HCM.

- Website nhập điểm đi / điểm đến / giờ khởi hành → lấy các tuyến ứng viên từ OSRM → dự báo ETA từng tuyến bằng model Random Forest → đề xuất tuyến có ETA thấp nhất.
- Mở rộng: tối ưu giao nhiều điểm, theo dõi chuyến và cập nhật ETA khi có GPS mới.

## Cấu trúc

```
backend/        FastAPI (API so sánh tuyến, multistop, GPS, giao thông, tìm địa chỉ, đánh giá model)
  app/          Ứng dụng FastAPI
  src/          Thuật toán chọn tuyến, multistop, theo dõi chuyến
  tests/        pytest
frontend/       React + Vite + shadcn/ui (xem frontend/README.md)
eta_model/      Model ETA: training/, inference/, models/ (xem eta_model/README.md)
osm/routing/    Gọi OSRM (route, table), so khớp tuyến
osrm/           Chạy máy chủ OSRM riêng bằng Docker (xem osrm/README.md)
data/           Dữ liệu dùng cho backend và train
  scripts/      Thu dữ liệu TomTom, tạo cặp điểm, gom dữ liệu đo thật
  measured/     Hướng dẫn và nơi đặt dữ liệu đo thật (xem data/measured/README.md)
  pipeline/     Pipeline chuẩn hóa dữ liệu và kết quả output/
gps_data/       Dữ liệu và mô phỏng GPS
scripts/        benchmark_api.py: đo thời gian phản hồi API
docs/           api-contract.md (đặc tả API), benchmark/ (kết quả đo)
```

`data/*.csv` (trips_history, traffic_observations, road_segments) là bản mà backend và script train đang dùng. `data/pipeline/output/` là kết quả gốc của pipeline chuẩn hóa, cột hơi khác.

## Chạy nhanh

**Một lệnh, một địa chỉ duy nhất** (tự tạo `.venv`, cài thư viện lần đầu, bật OSRM riêng nếu đã chuẩn bị, build frontend rồi chạy backend — không cần mở riêng `npm run dev`, chỉ 1 local http://127.0.0.1:8000 có cả giao diện lẫn API):
```powershell
powershell -ExecutionPolicy Bypass -File start.ps1     # Windows
```
```bash
bash start.sh                                          # macOS / Linux
```
Thêm `-NoOsrm` / `--no-osrm` để không bật OSRM riêng, `-NoVenv` / `--no-venv` để dùng Python đang có.

**Đang sửa giao diện và muốn hot-reload?** Thêm `-Dev` / `--dev` để chạy 2 local như trước (backend `:8000` + Vite dev `:5173`), tiện khi code frontend vì không cần build lại mỗi lần sửa:
```powershell
powershell -ExecutionPolicy Bypass -File start.ps1 -Dev
```
```bash
bash start.sh --dev
```

Hoặc chạy từng phần bằng tay — **chạy chung 1 local** (build frontend, backend tự phục vụ cả giao diện):
```bash
cd frontend && npm install && npm run build && cd ..
cd backend
pip install -r requirements.txt
uvicorn app.main:app                 # http://127.0.0.1:8000  (vừa giao diện vừa API)
```

Hoặc **2 local riêng khi đang code frontend** (cần hot-reload):
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload        # http://127.0.0.1:8000/docs
```
```bash
cd frontend   # mở cửa sổ terminal khác
npm install
npm run dev                          # http://localhost:5173
```

**Cấu hình** (tùy chọn): sao chép `backend/.env.example` thành `backend/.env`.
- `OSRM_BASE_URL`: máy chủ OSRM. Mặc định là máy chủ demo công cộng; khi demo nên chạy OSRM riêng (`osrm/README.md`).
- `OSRM_CACHE_TTL_S`: thời gian giữ cache tuyến OSRM (giây, mặc định `60`). Lưu ý: trong khoảng TTL này, cache có thể trả tuyến cũ khi đường thay đổi đột xuất; đặt `0` để tắt cache.
- `NOMINATIM_EMAIL`: email liên hệ khi tìm địa chỉ.
- `API_KEY` và `ALLOW_INSECURE_DELETE`: `DELETE /api/version/trips/{id}` yêu cầu header `X-API-Key` khớp `API_KEY`; nếu `API_KEY` không đặt thì mặc định trả `401` (trừ khi đặt `ALLOW_INSECURE_DELETE=1` cho môi trường dev/test).
- `MAX_STOPS_PER_TRIP`: số điểm dừng tối đa khi tạo chuyến `POST /api/version/trips` (mặc định `20`; khác với giới hạn `MAX_STOPS=5` của bộ tối ưu `/routes/multistop`).
- `USE_DEPOT_ON_FIRST_PING`: mặc định `1` (dùng đoạn `depot -> ping đầu` để nhận diện điểm giao ở ping đầu tiên; đặt `0` nếu xe không xuất phát từ depot).

Ảnh nền bản đồ dùng OpenGIS Việt Nam (MapLibre GL JS) qua `VITE_OPENGIS_BASE_URL`.

## Model ETA

```bash
python eta_model/training/train_route_eta_model.py
```
Tự dùng `data/trips_history.csv`, `data/tomtom_trips.csv`, `data/measured_trips.csv` (nếu có), lấy thời gian OSRM cho từng cặp điểm, in bảng so sánh Baseline / RF cũ / RF mới, lưu `eta_model/models/route_eta_model.joblib` và báo cáo `.metrics.json`. Kết quả xem trên tab **Đánh giá mô hình** của website. Chi tiết: `eta_model/README.md`.

Thêm dữ liệu:
- Dự báo TomTom: `data/scripts/collect_tomtom.py`, thêm cặp điểm bằng `data/scripts/make_od_pairs.py`.
- Dữ liệu đo thật: `data/measured/README.md`.

## Kiểm thử

```bash
cd backend && pytest                 # test backend
cd frontend && npm run build         # kiểm tra frontend build được
python scripts/benchmark_api.py      # đo thời gian phản hồi (backend phải đang chạy)
```

GitHub Actions (`.github/workflows/ci.yml`) tự chạy hai bước đầu cho mọi Pull Request.

## Quy trình làm việc nhóm

1. Luôn tạo nhánh mới từ `main` mới nhất: `git checkout main && git pull && git checkout -b ten-nhanh`.
2. Commit và push nhánh bằng git. **Không xóa/upload thư mục qua giao diện web GitHub** (dễ xóa nhầm code của người khác).
3. Mở Pull Request vào `main`, chờ CI xanh và ít nhất 1 người duyệt rồi mới merge.
4. Sau khi PR được merge, xóa nhánh cũ và tạo nhánh mới từ `main` cho việc tiếp theo.

Dữ liệu bản đồ © OpenStreetMap contributors (ODbL).
