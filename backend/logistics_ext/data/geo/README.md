# Dữ liệu bản đồ cho kiểm tra toạ độ điểm giao

`vn_geo_quality.sqlite` — trích từ `vietnam.mbtiles` (bản đồ vector Việt Nam của OpenGIS Việt Nam,
maps.opengis.vn, bản dựng 2026-12-02) bằng `scripts/extract_map_layers.py`:

- zoom 13, vùng TP.HCM (sau sáp nhập 2025): lớp mặt nước (`water`) và ranh giới phường/xã (`admin_commune`)
- zoom 8, toàn Việt Nam: ranh giới tỉnh/thành (`admin_province`)

Dùng bởi `logistics_ext/services/shared/geo_quality.py`. Tạo lại:

```bash
python scripts/extract_map_layers.py --mbtiles /đường/dẫn/vietnam.mbtiles
```

## Nguồn và giấy phép

- © OpenStreetMap contributors — Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright
- Ranh giới hành chính 2025: thanglequoc (MIT), HuyChuong (CC BY 4.0)
- Đóng gói tile: OpenGIS Việt Nam (maps.opengis.vn)

File này là cơ sở dữ liệu phái sinh từ OpenStreetMap nên phải giữ ghi chú nguồn ở trên khi phân phối lại.
