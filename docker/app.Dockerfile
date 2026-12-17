# Dockerfile cho toàn bộ ứng dụng (backend FastAPI + giao diện /ext + frontend React build sẵn),
# phục vụ phục vụ trên CÙNG MỘT cổng (giống cách start.sh/start.ps1 chạy cục bộ: port 8000) —
# xem logistics_ext/main.py (_FRONTEND_DIST mount "/", router /ext/api, static /ext).
#
# audit 12/2026 (Phase Docker, backend-architecture.md "Infrastructure: Docker..."): đặt Dockerfile
# ở docker/ (không phải trong backend/ hay frontend/) và build với context là GỐC REPO, để KHÔNG
# phải tạo/sửa bất kỳ file nào bên trong frontend/ (thư mục code gốc, không được đụng vào) — xem
# docker-compose.yml ở gốc repo, `context: ..`.
#
# Vì sao copy cả gốc repo (không chỉ backend/): app/__init__.py (code gốc) tự thêm gốc repo vào
# sys.path để `from eta_model...`, `from osm.routing...` chạy được — eta_model/, osm/, gps_data/,
# data/ ở gốc repo PHẢI có mặt đúng vị trí tương đối so với backend/, không thể tách rời.
#
# Build:   docker build -f docker/app.Dockerfile -t logistics-eta-system .   (chạy từ gốc repo)
# Chạy:    docker compose up    (xem docker-compose.yml ở gốc repo)

# ---- Giai đoạn 1: build frontend React (Vite) thành file tĩnh ----
FROM node:22-slim AS frontend-build
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build
# Kết quả: /src/frontend/dist

# ---- Giai đoạn 2: runtime Python, phục vụ cả backend lẫn frontend đã build ----
FROM python:3.14-slim AS runtime
WORKDIR /app

# eta_model/osm/osrm-client gọi tới cần thư viện hệ thống tối thiểu để biên dịch 1 số gói khoa học
# dữ liệu (scikit-learn, pandas) nếu không có sẵn wheel cho kiến trúc máy build.
RUN apt-get update && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Toàn bộ gốc repo (trừ phần đã loại ở .dockerignore: node_modules, .git, docs, tests, dist cũ...)
COPY . .
# Chép frontend đã build từ giai đoạn 1 vào đúng vị trí logistics_ext/main.py mong đợi
# (<gốc repo>/frontend/dist — xem main.py: _FRONTEND_DIST = parents[2] / "frontend" / "dist").
COPY --from=frontend-build /src/frontend/dist /app/frontend/dist

WORKDIR /app/backend
EXPOSE 8000

# Không đặt sẵn EXT_ADMIN_USER/EXT_ADMIN_PASSWORD/EXT_BOOTSTRAP_DEMO trong image — đúng nguyên tắc
# đã chốt ở PR #34 (không tự tạo tài khoản ngầm định); truyền qua `environment:` trong
# docker-compose.yml hoặc `docker run -e ...` nếu cần bootstrap tài khoản đầu tiên.
CMD ["uvicorn", "logistics_ext.main:app", "--host", "0.0.0.0", "--port", "8000"]
