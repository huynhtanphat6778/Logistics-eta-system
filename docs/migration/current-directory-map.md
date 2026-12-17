# Bản đồ cấu trúc thư mục hiện tại

Ảnh chụp thực tế tại commit `4f919ff` (2026-12-17), lấy bằng `find`, không suy đoán. Đánh dấu
`[BẢO VỆ]` theo đúng danh sách người dùng đã xác nhận trong yêu cầu — không tự thêm/bớt phạm vi.

```
logistics-eta-system/
├─ backend/
│  ├─ app/                                   [BẢO VỆ] FastAPI gốc
│  │  ├─ api/v1/                             routers: real_routes, endpoints, trips, model_info, geocode
│  │  ├─ schemas/                            gps.py, route.py, trip.py
│  │  ├─ services/                           multistop_optimizer, osrm_adapter, osrm_client,
│  │  │                                      realtime_eta_service, route_selector,
│  │  │                                      trip_replay_service, trip_state_service
│  │  └─ main.py
│  ├─ src/                                   [BẢO VỆ] thuật toán dùng chung (đứng ngoài app/)
│  │  ├─ delay_risk_detector.py              đánh giá rủi ro trễ + quyết định tính lại tuyến
│  │  ├─ multistop_optimizer.py              bộ tối ưu thứ tự giao 1 xe (bản backend/src)
│  │  ├─ osrm_client.py, route_selector.py, reopt_experiment.py, trip_tracker.py
│  ├─ data/                                  [BẢO VỆ] dữ liệu riêng của backend (khác data/ gốc)
│  ├─ examples/
│  ├─ logistics_ext/                         ĐANG PHÁT TRIỂN — phần mở rộng, chia tầng
│  │  ├─ core/                               config, errors, db (SQLite riêng), security, ratelimit, queue
│  │  │  └─ data/logistics_ext.db            CSDL mở rộng (không commit — .gitignore)
│  │  ├─ adapters/
│  │  │  └─ legacy_eta.py                    cầu nối DUY NHẤT (theo quy ước) sang app/
│  │  ├─ services/                           17 file: accounts, alerts, audit, exceptions,
│  │  │                                      idempotency, lifecycle, notifications, orders,
│  │  │                                      reopt, routes, simulation, tracking, vehicles,
│  │  │                                      vrp, zones (+ __init__)
│  │  ├─ schemas/                            auth, common, exceptions, orders, routes,
│  │  │                                      simulation, vehicles, zones
│  │  ├─ api/                                audit, auth, deps, exceptions, monitoring, orders,
│  │  │                                      realtime, reopt, routes, simulation, vehicles, zones
│  │  ├─ ml/
│  │  │  └─ risk_model.py                    mô hình hồi quy phân vị, tùy chọn (EXT_RISK_MODEL=1)
│  │  ├─ web/                                giao diện tĩnh /ext, KHÔNG build step
│  │  │  ├─ index.html + login.js            đăng nhập chung
│  │  │  ├─ staff.html + staff.js            trang nhân viên/quản lý (114 dòng JS)
│  │  │  ├─ shipper.html + shipper.js        trang shipper (45 dòng JS)
│  │  │  ├─ customer.html + customer.js      trang khách hàng (32 dòng JS)
│  │  │  ├─ common.js                        hàm & hằng số dùng chung (135 dòng)
│  │  │  └─ styles.css
│  │  ├─ main.py                             điểm khởi chạy: mount app gốc + router + /ext
│  │  └─ README.md
│  ├─ tests/                                 [BẢO VỆ-LIÊN QUAN] test hệ gốc — quy ước cho phép thêm
│  ├─ tests_ext/                             test phần mở rộng — tự do sửa
│  ├─ pytest.ini, pytest_ext.ini
│  ├─ requirements.txt, requirements-dev.txt
│  └─ README.md
├─ frontend/                                  [BẢO VỆ] React 19 + Vite, JS/JSX (không TS)
│  └─ src/
│     ├─ pages/                               11 trang + __tests__/ (5 file test)
│     ├─ components/                          map/ (OpenGisMap, DeliveryMarkers...), ui/ (10 file,
│     │                                        kiểu shadcn/radix), component dùng chung
│     ├─ services/                             13 file gọi API (1 file/nhóm chức năng)
│     ├─ store/                                Redux: authSlice, uiSlice, store.js + __tests__/
│     ├─ lib/, config/, test/
│     └─ main.jsx
├─ eta_model/                                  [BẢO VỆ] mô hình & suy luận ETA (24M)
│  ├─ data/trips_features.csv
│  ├─ inference/                               eta_features, predict_eta, route_eta_model
│  ├─ models/                                  rf_model_pipeline.joblib, route_eta_model.joblib (+.metrics.json)
│  └─ training/                                baseline, train_pipeline, train_route_eta_model
├─ data/                                       [BẢO VỆ] dữ liệu dùng để huấn luyện/so sánh (3.7M)
│  ├─ measured/, processed/, raw/, pipeline/, scripts/
│  └─ *.csv, *.json, data_dictionary.xlsx (gốc)
├─ gps_data/                                   [BẢO VỆ] dữ liệu GPS mô phỏng + báo cáo chất lượng (8.0M)
│  ├─ processed/, reports/, scripts/, simulated/
├─ osm/                                        routing/ (candidate_routes, route_service, osrm_config), examples/
├─ osrm/                                       hạ tầng OSRM tự host (docker-compose, script chuẩn bị)
├─ scripts/                                    script đánh giá/huấn luyện cấp dự án (benchmark_api,
│                                               eval_delay_warning, eval_risk_model, train_risk_model...)
├─ docs/                                       tài liệu — bao gồm các file Phase 0-2 mới tạo
│  ├─ architecture.md, extension.md, cau-truc-du-an.md (tài liệu đã có từ trước, không sửa)
│  ├─ migration/                               ← Phase 0-2 (file mới)
│  └─ architecture/                            ← Phase 2 (file mới)
├─ .github/workflows/
│  ├─ ci.yml                                   3 job: Backend (ubuntu+windows), Frontend (1 job build+lint+vitest)
│  └─ ci-ext.yml                               2 job: Extension (ubuntu+windows) — tổng 5 job đúng như mô tả
├─ start.sh / start.ps1                        script khởi chạy tiện lợi (editable)
└─ README.md
```

## Ghi chú về ranh giới "bảo vệ"

- `backend/app`, `backend/src`, `eta_model`, `data`, `gps_data`, `frontend`: đúng như xác nhận,
  không sửa nếu chưa được người dùng đồng ý từng thay đổi cụ thể.
- `backend/tests`: thuộc vùng "liên quan tới bảo vệ" — quy ước hiện tại của dự án (do chính nhóm
  ghi trong `docs/cau-truc-du-an.md`) cho phép **thêm** test tại đây, không có nghĩa là được sửa
  test hiện có hay code `app/`/`src/` mà test đó đang kiểm tra.
- `backend/logistics_ext`, `backend/tests_ext`, `start.sh`/`start.ps1`: tự do sửa.
- `docs/`: thư mục tài liệu nói chung được phép ghi; nhiệm vụ này chỉ tạo file mới dưới
  `docs/migration/` và `docs/architecture/`, không sửa các file `docs/*.md` đã có từ trước.
